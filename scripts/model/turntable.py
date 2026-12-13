# SPDX-License-Identifier: GPL-3.0-or-later
# Code only. Artwork and other project assets are separately licensed. See LICENSE and NOTICE.md.
"""Run from the finished .blend with Blender 4.5 background mode."""
import bpy
from pathlib import Path
from math import tau,radians
folder=Path(__file__).resolve().parent.parent
sc=bpy.context.scene
sc.render.engine='BLENDER_EEVEE_NEXT'
sc.eevee.taa_render_samples=16
sc.render.resolution_x=1200;sc.render.resolution_y=1200
sc.render.resolution_percentage=100
sc.render.fps=30;sc.render.fps_base=1
sc.world.use_nodes=True
bg=sc.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(1,1,1,1);bg.inputs[1].default_value=1
sc.render.film_transparent=False
sc.render.image_settings.file_format='FFMPEG'
sc.render.ffmpeg.format='MPEG4'
sc.render.ffmpeg.codec='H264'
sc.render.ffmpeg.constant_rate_factor='PERC_LOSSLESS'
sc.render.ffmpeg.ffmpeg_preset='GOOD'
sc.render.ffmpeg.audio_codec='NONE'
sc.render.filepath=str(folder/'04_预览'/'09_菲比啾比_360度.mp4')
sc.render.use_file_extension=False
sc.frame_start=1;sc.frame_end=300
cm=sc.camera
cm.location=(0,-4.6,.535+0.16)
cm.rotation_euler=(radians(88),0,0)
cm.data.ortho_scale=1.24
model=bpy.data.objects['菲比啾比   /   Phoebe Jubi']
for frame,angle in [(1,0),(301,-tau)]:
    model.rotation_euler[2]=angle
    model.keyframe_insert('rotation_euler',index=2,frame=frame)
for fc in model.animation_data.action.fcurves:
    for key in fc.keyframe_points:key.interpolation='LINEAR'
bpy.ops.render.render(animation=True)

