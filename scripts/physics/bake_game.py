# SPDX-License-Identifier: GPL-3.0-or-later
# Code only. Artwork and other project assets are separately licensed. See LICENSE and NOTICE.md.
"""Bake T-pose offsets into the game sample. The base FBX always remains unanimated."""
sc.frame_start=1;sc.frame_end=181;sc.render.fps=30;sc.render.fps_base=1.
basis={n:arm.bones[gn[n]].matrix_local.to_quaternion() for n in game}
prev={}
for f,(move,q,values) in enumerate(samples,1):
    for n in game:
        posebone=actor.pose.bones[gn[n]]
        local=q[gp(n)].inverted()@q[n] if gp(n) else q[n]
        r=(basis[n].inverted()@local@basis[n]).normalized()
        if n in prev and r.dot(prev[n])<0:r.negate()
        prev[n]=r.copy()
        posebone.rotation_mode='QUATERNION';posebone.rotation_quaternion=r
        posebone.keyframe_insert('rotation_quaternion',frame=f,group=gn[n])
        if n=='Root':
            posebone.location=basis[n].inverted()@move
            posebone.keyframe_insert('location',frame=f,group=gn[n])
    for k,val in zip(morphs,values):
        sh=me.shape_keys.key_blocks[k]
        sh.value=val;sh.keyframe_insert('value',frame=f,group='Expression')
actor.animation_data.action.name='Jubi_Step'
sc.name='Jubi_Step'
sc.frame_set(1)
savegame('Jubi_'+tag+'_Step.fbx',True)

