# SPDX-License-Identifier: GPL-3.0-or-later
# Code only. Artwork and other project assets are separately licensed. See LICENSE and NOTICE.md.
"""Interchange export from the unanimated, bound .blend. Keep the armature skin and shape targets."""
import bpy,sys,os
from pathlib import Path
DIR=Path(__file__).resolve().parent.parent
sc=bpy.context.scene
rig=next(o for o in sc.objects if o.type=='ARMATURE')
if rig.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
assert not (rig.animation_data and rig.animation_data.action)
for h,title in [(1,'戴帽'),(0,'摘帽')]:
    rig['戴帽']=h;rig.update_tag();sc.frame_set(1)
    bpy.context.view_layer.update()
    assert any(o.name.startswith('帽檐') and o.visible_get() for o in sc.objects)==bool(h)
    assert any(o.name.startswith('摘帽') and o.visible_get() for o in sc.objects)==(not h)
    print('EXPORTING',title,len([o for o in sc.objects if o.visible_get() and o.type=='MESH']))
    bpy.ops.export_scene.gltf(filepath=str(DIR/'03_通用模型'/('菲比啾比_蒙皮_'+title+'.glb')),
        use_active_scene=True,use_visible=True,export_format='GLB',export_animations=False,
        export_cameras=False,export_lights=False,export_yup=True,export_apply=False,
        export_materials='EXPORT',export_vertex_color='ACTIVE',export_normals=True,export_texcoords=False,
        export_extras=False,export_skins=True,export_def_bones=True,export_morph=True,
        export_morph_normal=False,export_morph_tangent=False,export_rest_position_armature=True)

