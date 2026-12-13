# SPDX-License-Identifier: GPL-3.0-or-later
# Code only. Artwork and other project assets are separately licensed. See LICENSE and NOTICE.md.
"""Test FBX in Blender's importer and PMX through a temporary MMD Tools 4.5.14 install."""
import bpy,numpy as np,os,sys,math
from pathlib import Path
from mathutils import Vector,Matrix
D=Path(__file__).resolve().parent.parent
Q=Path(os.environ['PHOEBE_QA'])
bpy.ops.wm.read_factory_settings(use_empty=True)
LIB=Path(os.environ.get('PHOEBE_LIB',str(Q)))
sys.path[:0]=[str(LIB)]+[str(w) for w in (LIB/'blender_addon'/'wheels').glob('*.whl')]
import blender_addon as mmd_tools
mmd_tools.register()
def xyz(o):
    o=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    a=np.empty(len(o.data.vertices)*3,'f')
    o.data.vertices.foreach_get('co',a)
    return a.reshape(-1,3)
def render(o,tag):
    sc=bpy.context.scene
    sc.render.engine='BLENDER_EEVEE_NEXT';sc.eevee.taa_render_samples=18
    sc.view_settings.view_transform='Standard'
    sc.render.film_transparent=True
    sc.render.resolution_x=1024;sc.render.resolution_y=1240;sc.render.resolution_percentage=100
    bpy.ops.object.camera_add(location=(0,-5,.529))
    sc.camera=bpy.context.object;sc.camera.rotation_euler=(math.pi*.5,0,0)
    sc.camera.data.type='ORTHO';sc.camera.data.ortho_scale=1.31
    sc.render.filepath=str(Q/(tag+'.png'))
    bpy.ops.render.render(write_still=True)
    sc.camera=None
def check(k,tag):
    bpy.context.scene.frame_set(1)
    bpy.ops.object.select_all(action='SELECT')
    for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
    for im in list(bpy.data.images):
        if im.source=='FILE':bpy.data.images.remove(im)
    if k=='PMX':
        source=next((D/'05_MMD'/tag).glob('*.pmx'))
        bpy.ops.mmd_tools.import_model(filepath=str(source),scale=.08,rename_bones=False,clean_model=False,remove_doubles=False,fix_bone_order=False)
        name='左腕'
        nr=sum(o.mmd_type=='RIGID_BODY' for o in bpy.context.scene.objects)
        nj=sum(o.mmd_type=='JOINT' for o in bpy.context.scene.objects)
        print('MMD_NATIVE',nr,nj)
        assert nr==40 and nj==43
    else:
        source=D/'06_Game'/tag/('Jubi_'+tag+'.fbx')
        bpy.ops.import_scene.fbx(filepath=str(source),use_image_search=False)
        name='LeftUpperArm'
    rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
    mesh=max((o for o in bpy.context.scene.objects if o.type=='MESH'),key=lambda o:len(o.data.vertices))
    bones=rig.pose.bones
    print('IMPORTED',k,tag,len(bones),len(mesh.data.vertices),list(mesh.data.shape_keys.key_blocks.keys()),flush=True)
    tex=next(im for im in bpy.data.images if im.source=='FILE' and 'Jubi' in im.name)
    print('TEXTURE',tex.name,tuple(tex.size),rig.matrix_world.to_scale()[:],mesh.dimensions[:])
    assert tuple(tex.size)==(2048,2048)
    assert len(mesh.data.shape_keys.key_blocks)>=7
    assert abs(mesh.dimensions.z-(1.045 if tag=='Hat' else .956))<.04
    before=xyz(mesh)
    b=bones[name];old=b.matrix_basis.copy()
    b.rotation_mode='XYZ';b.rotation_euler.x+=.32
    bpy.context.view_layer.update()
    diff=np.linalg.norm(xyz(mesh)-before,axis=1)
    print('TEST_ARM',k,np.count_nonzero(diff>.0001),np.max(diff),flush=True)
    assert np.count_nonzero(diff>.0001)>200
    b.matrix_basis=old;bpy.context.view_layer.update()
    if k=='PMX':
        ik=[(p.name,c.subtarget) for p in bones for c in p.constraints if c.type=='IK']
        print('IK',ik,flush=True)
        assert len(ik)==4
        ctrl=bones['左足ＩＫ']
        save=ctrl.matrix_basis.copy();ankle=bones['左足首'].head.copy()
        ctrl.matrix=Matrix.Translation(Vector((.01,-.023,.023)))@ctrl.matrix
        bpy.context.view_layer.update()
        print('LEFT_IK',tuple(bones['左足首'].head-ankle))
        assert (bones['左足首'].head-ankle).length>.01
        ctrl.matrix_basis=save
    else:
        assert len(bones)==71
        assert bones['LeftHand'].parent.name=='LeftLowerArm'
        assert bones['RightFoot'].parent.name=='RightLowerLeg'
        assert abs(bones['LeftHand'].head.z-bones['LeftUpperArm'].head.z)<.0001
    bpy.context.view_layer.update()
    # Use flat colour to compare the imported texture with Blender's original vertex paint.
    for mat in mesh.data.materials:
        mat.use_nodes=True;mat.use_backface_culling=True;nt=mat.node_tree;nt.nodes.clear()
        img=nt.nodes.new('ShaderNodeTexImage');img.image=tex
        shade=nt.nodes.new('ShaderNodeEmission');out=nt.nodes.new('ShaderNodeOutputMaterial')
        nt.links.new(img.outputs[0],shade.inputs[0]);nt.links.new(shade.outputs[0],out.inputs[0])
    render(mesh,k+tag)
    if k=='PMX':
        bpy.ops.object.select_all(action='DESELECT')
        root=rig.parent
        print('ROOT',root.name,root.mmd_type,flush=True)
        root.hide_set(False);root.select_set(True)
        bpy.context.view_layer.objects.active=root
        vm=D/'05_MMD'/'Jubi_Step.vmd'
        bpy.ops.mmd_tools.import_vmd(filepath=str(vm),directory=str(vm.parent)+os.sep,files=[{'name':vm.name}],scale=.08,rename_bones=False,update_scene_settings=True)
        hand='左手首'
    else:
        for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
        bpy.ops.import_scene.fbx(filepath=str(D/'06_Game'/tag/('Jubi_'+tag+'_Step.fbx')),use_image_search=False,anim_offset=0)
        rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
        mesh=next(o for o in bpy.context.scene.objects if o.type=='MESH')
        hand='LeftHand'
        for mat in mesh.data.materials:
            mat.use_nodes=True;mat.use_backface_culling=True;nt=mat.node_tree;nt.nodes.clear()
            img=nt.nodes.new('ShaderNodeTexImage');img.image=tex
            shade=nt.nodes.new('ShaderNodeEmission');out=nt.nodes.new('ShaderNodeOutputMaterial')
            nt.links.new(img.outputs[0],shade.inputs[0]);nt.links.new(shade.outputs[0],out.inputs[0])
    print('ACTION',rig.animation_data.action.name,rig.animation_data.action.frame_range[:],flush=True)
    loc=[];blink=[];mouth=[]
    for frame in range(1,182):
        bpy.context.scene.frame_set(frame)
        keys=mesh.data.shape_keys.key_blocks
        blink.append(keys['まばたき' if k=='PMX' else 'Blink'].value)
        mouth.append(keys['あ' if k=='PMX' else 'MouthOpen'].value)
        loc.append(np.array(rig.matrix_world@rig.pose.bones[hand].head))
        if frame==24 and tag=='Hat':
            for name in (['下半身','上半身','上半身2','上半身3','左肩','左腕','左腕捩','左ひじ','左手捩','左手首'] if k=='PMX' else ['Hips','Spine','Chest','UpperChest','LeftShoulder','LeftUpperArm','ArmTwist_L','LeftLowerArm','ForearmTwist_L','LeftHand']):
                b=rig.pose.bones[name]
                q=b.matrix.to_quaternion()@b.bone.matrix_local.to_quaternion().inverted()
                print('MATCH',name,np.rint(np.array(rig.matrix_world@b.head)*1000),np.round(q[:],3),q.angle,flush=True)
        if frame in [24,83,143] and tag=='Hat':render(mesh,k+tag+str(frame))
    print('WRIST',k,tag,np.round(np.array(loc)[[0,23,53,82,113,142,180]]*1000,1),flush=True)
    print('MORPH RANGES',k,max(blink),max(mouth))
    assert max(blink)>.77 and max(mouth)>.77
    if k=='PMX':paired[tag]=np.array(loc)
    else:
        gap=np.linalg.norm(np.array(loc)-paired[tag],axis=1)
        print('PMX-FBX WRIST ERROR mm',len(gap),max(gap)*1000,int(np.argmax(gap))+1)
        assert max(gap)<.003
    assert np.ptp(np.array(loc)[:,2])>.12 and np.linalg.norm(loc[0]-loc[-1])<.003
    print('PASS',k,tag)
paired={}
for tag in ['Hat','Bare']:
    for k in ['PMX','FBX']:check(k,tag)
mmd_tools.unregister()

