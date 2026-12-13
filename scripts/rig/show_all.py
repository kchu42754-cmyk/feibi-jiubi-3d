# SPDX-License-Identifier: GPL-3.0-or-later
# Code only. Artwork and other project assets are separately licensed. See LICENSE and NOTICE.md.
"""Display the full skeleton in the current session. This does not save the file."""
import bpy
arm=next(ob for ob in bpy.context.scene.objects if ob.type=='ARMATURE')
for c in arm.data.collections:c.is_visible=True
arm.data.show_bone_custom_shapes=False
arm.data.display_type='OCTAHEDRAL'
arm.show_in_front=True
for area in bpy.context.screen.areas:
    if area.type=='PROPERTIES':area.spaces.active.context='DATA'
print('ALL BONES',len(arm.data.bones),sum(c.is_visible for c in arm.data.collections))

