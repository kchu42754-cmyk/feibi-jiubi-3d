# SPDX-License-Identifier: GPL-3.0-or-later
# Code only. Artwork and other project assets are separately licensed. See LICENSE and NOTICE.md.
"""Validate installed and embedded panel, a real armature disturbance and collision response."""
import bpy,sys,os,math,numpy as np
from pathlib import Path
from mathutils import Euler
src=Path(__file__).resolve().parent
text=bpy.data.texts['啾比物理.py']
assert text.as_string().strip()==(src/'jubi_physics.py').read_text(encoding='utf-8-sig').strip()
env={'__name__':'__main__'};exec(compile(text.as_string(),'physics','exec'),env)
sc=bpy.context.scene;rig=env['getrig'](sc);rig['循环动作']=False
assert bpy.ops.jubi.show_physics()=={'FINISHED'}
cc=bpy.data.collections[env['PREVIEW']]
assert not cc.hide_viewport and len(cc.objects)==38
bpy.context.view_layer.update()
for ob in cc.objects:
    # In rest pose these wire objects should overlay the original reference coordinates.
    assert np.max(abs(np.array(ob.matrix_world)-np.eye(4)))<.001
assert bpy.ops.jubi.show_physics()=={'FINISHED'}
sc.frame_start=1;sc.frame_end=64
# Ensure baking an unkeyed scene also works and round-trips.
assert bpy.ops.jubi.bake_physics()=={'FINISHED'}
assert bpy.ops.jubi.undo_physics()=={'FINISHED'}
assert not rig.animation_data.action
head=rig.pose.bones['Head']
basis=head.bone.matrix_local.to_3x3()
for f,pitch,yaw in [(1,0,0),(9,3,12),(19,-14,-12),(29,-14,4),(39,5,17),(46,0,0),(64,0,0)]:
    q=Euler((math.radians(pitch),0,math.radians(yaw))).to_matrix()
    head.rotation_euler=(basis.transposed()@q@basis).to_euler()
    head.keyframe_insert('rotation_euler',frame=f)
old=rig.animation_data.action.name
rig['身体碰撞']=False
s0=env['Simulation'](sc,rig);s0.solve()
rig['身体碰撞']=True
s=env['Simulation'](sc,rig);s.solve()
dist=np.linalg.norm(np.array(s.debug)-np.array(s0.debug),axis=2)
print('CONTACT DELTA mm',np.max(dist[:,:15])*1000, np.unravel_index(np.argmax(dist),dist.shape))
assert np.max(dist[:,:15])>.002
assert bpy.ops.jubi.bake_physics()=={'FINISHED'}
assert rig.animation_data.action.name!=old
for i in [1,14,20,23,36,50]:
    sc.frame_set(i)
    assert max((rig.pose.bones[n].tail-env['Vector'](s.debug[i-1][k])).length for k,n in enumerate(env['DYN']))<.0001
assert bpy.ops.jubi.undo_physics()=={'FINISHED'}
assert rig.animation_data.action.name==old
print('PANEL PASS')

