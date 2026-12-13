# SPDX-License-Identifier: GPL-3.0-or-later
# Code only. Artwork and other project assets are separately licensed. See LICENSE and NOTICE.md.
"""Read-only tests against the reopened Blender rigs, including pose and facial controls."""
import bpy,os,sys
import numpy as np
from mathutils import Vector
from pathlib import Path
sc=bpy.context.scene
rig=next(o for o in sc.objects if o.type=='ARMATURE')
meshes=[o for o in sc.objects if o.type=='MESH']
bones=rig.pose.bones
print('RIG',rig.mode,len(bones),'bones',len([b for b in bones if b.bone.use_deform]),'deform',len([b for b in bones if b.custom_shape]),'widgets',len(meshes),'meshes')
assert len(bones)==82 and len(meshes)==158
assert all(any(m.type=='ARMATURE' and m.object==rig for m in o.modifiers) for o in meshes)
assert not bpy.utils.blend_paths()
assert all(bones[n].custom_shape is not None for n in ['Root','Chest','HandIK.L','Head','FootIK.R'])
def check_keys():
    for o in meshes:
        if o.animation_data:assert all(f.driver.is_valid for f in o.animation_data.drivers)
        if o.data.shape_keys:assert all(f.driver.is_valid for f in o.data.shape_keys.animation_data.drivers)
def visible():
    count=[o.name for o in meshes if o.visible_get() and '脸颊' in o.name and '轮廓' not in o.name]
    assert len(count)==1
    assert count[0].startswith(['微笑','星星眼','闭眼笑','气鼓鼓'][rig['表情']])
    assert any(o.name.startswith('帽檐') and not o.hide_render for o in meshes)==bool(rig['戴帽'])
    assert any(o.name.startswith('摘帽') and not o.hide_render for o in meshes)!=bool(rig['戴帽'])
    assert all(o.hide_render==o.hide_viewport for o in meshes)
def switch():
    rig.update_tag();bpy.context.view_layer.update()
def pos(n):
    o=bpy.data.objects[n].evaluated_get(bpy.context.evaluated_depsgraph_get())
    a=np.empty(len(o.data.vertices)*3,'f')
    o.data.vertices.foreach_get('co',a)
    return a.reshape(-1,3)
def test_clean():
    total=0;maxerr=0.; maxinf=0; used=set()
    for o in meshes:
        assert all(bones.get(g.name) and bones[g.name].bone.use_deform for g in o.vertex_groups)
        used.update(g.name for g in o.vertex_groups)
        for v in o.data.vertices:
            maxinf=max(maxinf,len(v.groups))
            total+=1
            maxerr=max(maxerr,abs(sum(g.weight for g in v.groups)-1))
    missing={b.name for b in bones if b.bone.use_deform}-used
    print('DEFORM',len(used),'max influences',maxinf,'empty joints',missing)
    assert maxerr<1e-5 and maxinf<=4 and not missing
    print('WEIGHTS',total,'error',maxerr)
    for f in range(4):
        for h in [0,1]:
            rig['表情']=f;rig['戴帽']=h;switch()
            visible();check_keys()
    rig['表情']=0;switch()
    for prop,n,dimension in [('眨眼','微笑 | 瞳缘.L',2),('视线左右','微笑 | 瞳缘.L',0),('视线上下','微笑 | 瞳缘.L',2),('张嘴','微笑 | 小嘴',2)]:
        before=pos(n).copy()
        rig[prop]=1.;switch()
        difference=np.max(np.abs(before[:,dimension]-pos(n)[:,dimension]))
        print('FACIAL',prop,round(float(difference)*1000,2))
        assert difference>.004
        rig[prop]=0.;switch()
    for n,target in [('HandIK.L','连指手套.L'),('FootIK.R','短袜与圆头鞋.R'),('Hips','外套 • 连摆与藏青里衬'),('Hat','帽檐 • 月弧')]:
        before=pos(target).copy()
        p=bones[n];p.location=p.bone.matrix_local.to_3x3().inverted()@Vector((0,-.03,.04))
        switch()
        dist=np.linalg.norm(pos(target)-before,axis=1).mean()
        print('CTRL',n,'deformed',round(1000*float(dist),2))
        assert dist>.008
        p.location=(0,0,0);switch()
    for n in ['手部 IK.R','脚部 IK.L']:
        rig[n]=0.;switch()
        mb='Forearm.R' if '手' in n else 'Shin.L'
        assert bones[mb].constraints[0].influence==0.
        rig[n]=1.;switch()
def test_demo():
    assert sc.frame_end==144 and abs(sc.render.fps-24)<.01
    past={};worst={};maxmiss={}
    stances=set()
    for f in range(1,146):
        sc.frame_set(f);visible()
        stances.add(rig['表情'])
        if f==1:start={b.name:b.matrix.copy() for b in bones}
        for b in bones:
            q=b.matrix.to_quaternion()
            if b.name in past:
                change=q.rotation_difference(past[b.name]).angle*180/np.pi
                worst[b.name]=max(worst.get(b.name,(0,0)),(round(min(change,360-change),2),f))
            past[b.name]=q
        for s in ('.L','.R'):
            for top,tip in [('HandIK','Forearm'),('FootIK','Shin')]:
                name=top+s
                maxmiss[name]=max(maxmiss.get(name,(0,0)),(round(1000.*(bones[name].head-bones[tip+s].tail).length,3),f))
    print('ROTATION',sorted(worst.items(),key=lambda r:-r[1][0])[:8])
    print('REACH',maxmiss)
    assert len(stances)==4
    assert max(a[0] for a in maxmiss.values())<.1
    assert max(a[0] for a in worst.values())<20.
    delta=max(abs(np.asarray(start[b.name])-np.asarray(b.matrix)).max() for b in bones)
    print('SEAM',float(delta))
    assert delta<.0005
    sc.frame_set(1);check_keys()
if rig.animation_data and rig.animation_data.action:test_demo()
else:test_clean()
print('PASS',sc.name)

