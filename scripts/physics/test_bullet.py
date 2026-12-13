# SPDX-License-Identifier: GPL-3.0-or-later
# Code only. Artwork and other project assets are separately licensed. See LICENSE and NOTICE.md.
"""Use MMD Tools in a disposable Blender process to exercise PMX rigid bodies."""
import bpy,sys,os,numpy as np
from pathlib import Path
D=Path(__file__).resolve().parent.parent
Q=Path(os.environ['PHOEBE_QA']);LIB=Path(os.environ['PHOEBE_LIB'])
bpy.ops.wm.read_factory_settings(use_empty=True)
sys.path.insert(0,str(LIB))
import blender_addon as mmd
mmd.register()
tag='Bare' if 'bare' in sys.argv else 'Hat'
src=next((D/'05_MMD'/tag).glob('*.pmx'))
bpy.ops.mmd_tools.import_model(filepath=str(src),scale=.08,rename_bones=False,clean_model=False,remove_doubles=False,fix_bone_order=False)
sc=bpy.context.scene
rig=next(o for o in sc.objects if o.type=='ARMATURE')
root=rig.parent
bpy.ops.object.select_all(action='DESELECT')
root.hide_set(False);root.select_set(True)
bpy.context.view_layer.objects.active=root
vm=D/'05_MMD'/'Jubi_Step.vmd'
bpy.ops.mmd_tools.import_vmd(filepath=str(vm),directory=str(vm.parent)+os.sep,files=[{'name':vm.name}],scale=.08,rename_bones=False,update_scene_settings=True)
sc.frame_set(1)
bpy.context.view_layer.objects.active=root
bpy.ops.mmd_tools.build_rig(non_collision_distance_scale=1.75,collision_margin=.0008)
sc.rigidbody_world.substeps_per_frame=6;sc.rigidbody_world.solver_iterations=24
sc.rigidbody_world.point_cache.frame_start=1;sc.rigidbody_world.point_cache.frame_end=181
sel=[b for b in rig.pose.bones if '髪中' in b.name or '裾0' in b.name or '髪外' in b.name or '髪内' in b.name]
assert len(sel)==23
allq=[];allp=[]
for fr in range(1,182):
    sc.frame_set(fr)
    vec=[];xyz=[]
    for p in sel:
        axis=p.bone.tail_local-p.bone.head_local; par=rig.pose.bones['頭' if '髪' in p.name else '裾全体']
        q=par.matrix.to_quaternion()@par.bone.matrix_local.to_quaternion().inverted()
        vec.append((q@axis).angle(p.tail-p.head)*180/np.pi)
        xyz.append(p.tail[:])
    allq.append(vec);allp.append(xyz)
print('DYNAMICS',tag,'max angle',np.max(allq),'max step',np.max(np.linalg.norm(np.diff(allp,axis=0),axis=2)),'max pos',np.max(np.abs(allp)))
print([(b.name,round(float(np.max(np.array(allq)[:,i])),1)) for i,b in enumerate(sel)])
assert np.isfinite(allp).all() and np.max(np.abs(allp))<1.2 and np.max(allq)>1.
assert np.max(np.linalg.norm(np.diff(allp,axis=0),axis=2))<.15
print('BULLET PASS',tag,flush=True)
mmd.unregister()

