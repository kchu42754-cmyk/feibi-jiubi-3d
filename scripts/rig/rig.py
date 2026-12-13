# SPDX-License-Identifier: GPL-3.0-or-later
# Code only. Artwork and other project assets are separately licensed. See LICENSE and NOTICE.md.
"""Phoebe Jubi. Build from the unmodified refined Blender source with Blender 4.5."""
import bpy,sys,os,math
from math import sin,cos,tau,pi,radians,atan2
from mathutils import Matrix,Vector,Quaternion,Euler
from pathlib import Path
import numpy as np
SRC=Path(__file__).resolve().parent
DIR=SRC.parent
QA=Path(os.environ.get('PHOEBE_QA',str(DIR/'02_预览')))
ARGS=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
TEST="test" in ARGS
sc=bpy.context.scene
assert '戴帽' in sc.name and '微笑' in sc.name
bpy.context.preferences.filepaths.save_version=0
sc.name='菲比啾比 • 绑定'
def sub(file):
    p=SRC/(file+'.py')
    exec(compile(p.read_text(encoding='utf-8-sig'),str(p),'exec'),globals())
def new_collection(name):
    cc=bpy.data.collections.new(name);sc.collection.children.link(cc)
    return cc
for s in list(bpy.data.scenes):
    if s.name.startswith(('02 ','03 ','04 ','05 ')):
        for cc in s.collection.children:
            if cc.name not in sc.collection.children:sc.collection.children.link(cc)
for s in list(bpy.data.scenes):
    if s!=sc:bpy.data.scenes.remove(s)
bpy.context.view_layer.update()
# The stationary underarm marks of the still model are replaced by the sleeve silhouette.
for o in list(sc.objects):
    if o.name.startswith('圆肩 • 嵌线'):bpy.data.objects.remove(o,do_unlink=True)
meshes=[o for o in sc.objects if o.type=='MESH']
def kind(o):return o.users_collection[0].name.split()[0]
for o in meshes:
    world=o.matrix_world.copy()
    o.parent=None
    o.matrix_parent_inverse=Matrix.Identity(4)
    o.data.transform(world);o.matrix_world=Matrix.Identity(4)
    o.hide_select=False
for o in list(sc.objects):
    if o.type=='EMPTY':bpy.data.objects.remove(o,do_unlink=True)
for cc in list(sc.collection.children):
    if len(cc.objects)==0:bpy.data.collections.remove(cc)
for t in list(bpy.data.texts):bpy.data.texts.remove(t)
bpy.ops.outliner.orphans_purge(do_recursive=True)
controls=new_collection('00  •  操作骨架')
arm=bpy.data.armatures.new('菲比啾比 · 全身绑定')
rig=bpy.data.objects.new('菲比啾比 | 角色控制',arm)
controls.objects.link(rig);rig.show_in_front=True;arm.display_type='OCTAHEDRAL'
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active=rig;rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
bones=arm.edit_bones
def V(p):return Vector(p)*.001
def bone(name,a,b,parent=None,deform=True,connect=False):
    ob=bones.new(name);ob.head=V(a);ob.tail=V(b)
    if parent:
        ob.parent=bones[parent];ob.use_connect=connect
    ob.use_deform=deform
    return ob
bone('Root',(0,0,0),(0,0,80),None,False)
bone('Hips',(0,0,208),(0,0,313),'Root')
bone('Chest',(0,0,313),(0,0,419),'Hips',True,True)
bone('Neck',(0,0,419),(0,0,455),'Chest',True,True)
bone('Head',(0,0,455),(0,0,722),'Neck',True,True)
bone('Hat',(0,27,872),(0,55,1010),'Head')
bone('Hair.A',(0,170,570),(0,181,376),'Head')
bone('Hair.B',(0,181,376),(0,215,213),'Hair.A',True,True)
bone('Hem',(0,0,305),(0,0,157),'Hips')
bone('Scarf',(-17,-114,389),(-29,-133,251),'Chest')
bone('Sash',(-56,-62,417),(-154,-84,293),'Chest')
bone('Charm',(67,-97,279),(83,-119,157),'Hips')
sides=[(-1,'.R'),(1,'.L')]
limbs=[]
for sign,d in sides:
    for a,b,c,top,mid,end,ctrl,pole,parent,reach in [
        ((55*sign,0,421),(122*sign,-10,343),(177*sign,-37,226),'Arm','Forearm','Hand','HandIK','Elbow','Chest',174),
        ((63*sign,0,211),(62*sign,-19,124),(61*sign,-3,42),'Thigh','Shin','Foot','FootIK','Knee','Hips',164)]:
        a,b,c=map(Vector,(a,b,c))
        tip=c+(Vector((12*sign,-7,-46)) if top=='Arm' else Vector((0,-70,-18)))
        target_parent='Chest' if top=='Arm' else 'Root'
        bone(top+d,a,b,parent)
        bone(mid+d,b,c,top+d,True,True)
        bone(end+d,c,tip,mid+d,True,True)
        bone(ctrl+d,c,tip,target_parent,False)
        ac=(c-a).normalized()
        normal=(b-a-(b-a).dot(ac)*ac).normalized()
        pivot=b+normal*reach
        bone(pole+d,pivot,pivot+Vector((0,0,32)),target_parent,False)
        limbs.append((top+d,mid+d,end+d,ctrl+d,pole+d))
bones['Sash'].parent=bones['Arm.R']
sub('extended_bones')
bpy.ops.object.mode_set(mode='POSE')
pb=rig.pose.bones
for p in pb:
    p.rotation_mode='XYZ'
def prop(name,val,lo,hi,desc):
    rig[name]=val
    rig.id_properties_ui(name).update(description=desc,min=lo,max=hi,soft_min=lo,soft_max=hi,default=val)
def driver(obj,path,expr,fields):
    f=obj.driver_add(path)
    dr=f.driver;dr.type='SCRIPTED'
    for key,field in fields.items():
        v=dr.variables.new();v.name=key;v.type='SINGLE_PROP'
        v.targets[0].id=rig;v.targets[0].data_path='["'+field+'"]'
    dr.expression=expr
    return f
prop('表情',0,0,3,'0 微笑   1 星星眼   2 闭眼笑   3 气鼓鼓')
prop('戴帽',1,0,1,'0 摘帽，1 戴帽。发顶与帽边发束自动切换')
prop('眨眼',0.,0.,1.,'闭合双眼，闭眼笑时无效')
prop('视线左右',0.,-1.,1.,'画面左为负，右为正')
prop('视线上下',0.,-1.,1.,'向上为正')
prop('张嘴',0.,0.,1.,'连续张开小嘴')
arm.pose_position='POSE'
def update():
    rig.update_tag()
    bpy.context.view_layer.update()
def add_ik(A,B,C,T,P):
    desc='手' if T.startswith('Hand') else '脚'
    opt=desc+'部 IK'+T[-2:]
    prop(opt,1.,0.,1.,'1 目标控制，0 正向旋转。切换时需手动匹配动作')
    ik=pb[B].constraints.new('IK')
    ik.name=desc+'部双节 IK'
    ik.target=rig;ik.subtarget=T;ik.pole_target=rig;ik.pole_subtarget=P
    ik.chain_count=2;ik.use_stretch=False;ik.iterations=128
    # Match rest roll and pole against Blender's evaluated two-link solver.
    def error(ang):
        ik.pole_angle=(ang+pi)%tau-pi
        update()
        return sum((pb[A].matrix[i][j]-arm.bones[A].matrix_local[i][j])**2 for i in range(3) for j in range(3))
    best=min((error(x),x) for x in np.arange(12)*tau/12)[1]
    step=tau/12
    for i in range(14):
        step*=.5
        best=min((error(x),x) for x in (best-step,best,best+step))[1]
    err=error(best)
    print('IK',B,round(ik.pole_angle,6),round(err,8),'tail mm',round(1000*(pb[B].tail-pb[T].head).length,6))
    driver(ik,'influence','w',{'w':opt})
    if T.startswith('Foot'):
        cp=pb[C].constraints.new('COPY_ROTATION')
        cp.target=rig;cp.subtarget=T
        cp.name='脚掌跟随目标'
        driver(cp,'influence','w',{'w':opt})
    else:
        # Relative orientation keeps the mitten aligned with the cuff in the neutral pose.
        cp=pb[C].constraints.new('COPY_ROTATION')
        cp.target=rig;cp.subtarget=T;cp.target_space='LOCAL';cp.owner_space='LOCAL';cp.mix_mode='AFTER'
        cp.name='手腕局部旋转'
        driver(cp,'influence','w',{'w':opt})
for limb in limbs:add_ik(*limb)
for s,d in sides:
    for n,t,factor in [('Forearm','Hand',.52),('Shin','Foot',.32)]:
        co=pb[n+'Twist'+d].constraints.new('COPY_ROTATION')
        co.name='末端轴向旋转分摊'
        co.target=rig;co.subtarget=t+d
        co.use_x=co.use_z=False;co.use_y=True
        co.target_space='LOCAL';co.owner_space='LOCAL';co.mix_mode='AFTER'
        co.influence=factor
    for j in ['Inner','Outer']:
        for i,n in enumerate(['Hair.A','Hair.B','Hair.Tip']):
            co=pb['Hair.'+j+str(i+1)+d].constraints.new('COPY_ROTATION')
            co.name='跟随中间发束'
            co.target=rig;co.subtarget=n
            co.target_space='LOCAL';co.owner_space='LOCAL';co.mix_mode='BEFORE'
bpy.ops.object.mode_set(mode='OBJECT')
update()
if 'solve' in ARGS:
    for p in pb:print('BONE',p.name,(p.matrix.translation-p.bone.matrix_local.translation).length)
else:
    sub('bind')
    sub('controls')
    sub('samples' if TEST else 'publish')

