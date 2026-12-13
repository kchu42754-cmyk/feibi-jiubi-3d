# SPDX-License-Identifier: GPL-3.0-or-later
# Code only. Artwork and other project assets are separately licensed. See LICENSE and NOTICE.md.
"""Compare all 23 animated joints in the baked reference motion with the simulated Blender action."""
import sys,os,bpy,numpy as np,csv
from pathlib import Path
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src))
import jubi_physics as j
D=src.parent;sc=bpy.context.scene;rig=j.getrig(sc)
with open(D/'骨骼对照.csv',encoding='utf-8-sig') as fp:names={r['Blender']:r for r in csv.DictReader(fp)}
def record(arm,kind,t):
    frame=int(t);bpy.context.scene.frame_set(frame,subframe=t-frame)
    mats=[]
    for n in j.DYN:
        p=arm.pose.bones[names[n][kind]]
        diff=p.matrix.to_quaternion()@p.bone.matrix_local.to_quaternion().inverted()
        mats.append((*(arm.matrix_world@p.head),*diff))
    return np.array(mats)
base=np.array([record(rig,'Blender',1.+f*.8) for f in range(181)])
bpy.ops.wm.read_factory_settings(use_empty=True)
sys.path.insert(0,os.environ['PHOEBE_LIB'])
import blender_addon as mmd
mmd.register()
for kind in ['MMD','FBX']:
    for tag in ['Hat','Bare']:
        for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
        sc=bpy.context.scene;sc.frame_set(1)
        if kind=='MMD':
            srcpmx=next((D/'05_MMD'/tag).glob('*.pmx'))
            bpy.ops.mmd_tools.import_model(filepath=str(srcpmx),scale=.08,rename_bones=False,clean_model=False,remove_doubles=False,fix_bone_order=False)
            rig=next(o for o in sc.objects if o.type=='ARMATURE')
            bpy.ops.object.select_all(action='DESELECT')
            root=rig.parent;root.hide_set(False);root.select_set(True)
            bpy.context.view_layer.objects.active=root
            vmd=D/'05_MMD'/'Jubi_Baked.vmd'
            bpy.ops.mmd_tools.import_vmd(filepath=str(vmd),directory=str(vmd.parent)+os.sep,files=[{'name':vmd.name}],scale=.08,rename_bones=False,update_scene_settings=True)
        else:
            bpy.ops.import_scene.fbx(filepath=str(D/'06_Game'/tag/('Jubi_'+tag+'_Step.fbx')),anim_offset=0)
            rig=next(o for o in sc.objects if o.type=='ARMATURE')
        move=np.array([record(rig,kind,f+1) for f in range(181)])
        dist=np.linalg.norm(move[:,:,:3]-base[:,:,:3],axis=-1)*1000
        rot=abs((move[:,:,3:]*base[:,:,3:]).sum(axis=-1))
        angle=np.degrees(np.arccos(np.clip(rot,-1,1)))*2
        print('BAKED JOINTS',kind,tag,'max mm',np.max(dist),'degrees',np.max(angle),flush=True)
        assert np.max(dist)<2. and np.max(angle)<1.
mmd.unregister()
print('BAKED PASS')

