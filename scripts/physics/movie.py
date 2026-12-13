# SPDX-License-Identifier: GPL-3.0-or-later
# Code only. Artwork and other project assets are separately licensed. See LICENSE and NOTICE.md.
"""Render the six-second action from the example file."""
from pathlib import Path
import bpy
DIR=Path(__file__).resolve().parent.parent
sc=bpy.context.scene
sc.render.resolution_x=1280;sc.render.resolution_y=1440
sc.render.resolution_percentage=100
sc.eevee.taa_render_samples=20
sc.render.film_transparent=False
sc.render.image_settings.file_format='FFMPEG'
sc.render.ffmpeg.format='MPEG4'
sc.render.ffmpeg.codec='H264'
sc.render.ffmpeg.constant_rate_factor='PERC_LOSSLESS'
sc.render.ffmpeg.ffmpeg_preset='GOOD'
sc.render.ffmpeg.audio_codec='NONE'
sc.render.filepath=str(DIR/'02_预览'/'01_菲比啾比_衣发物理.mp4')
sc.render.use_file_extension=False
bpy.ops.render.render(animation=True)

