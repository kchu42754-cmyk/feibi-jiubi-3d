# SPDX-License-Identifier: GPL-3.0-or-later
# Code only. Artwork and other project assets are separately licensed. See LICENSE and NOTICE.md.
"""Synchronized, orthographic three-quarter and rear views of the simulated action."""
from pathlib import Path
from mathutils import Vector,Matrix
from math import sin,cos,pi,atan2,radians
import bpy,sys,os
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src))
import jubi_physics as j
sc=bpy.context.scene;rig=j.getrig(sc)
out=src.parent/'02_预览'
if rig.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
sc.render.film_transparent=False
sc.render.resolution_percentage=100
sc.render.resolution_x=1920;sc.render.resolution_y=1080
sc.eevee.taa_render_samples=20
sc.render.filter_size=.95
cam=sc.camera;cam.location=(0,-6,.544);cam.rotation_euler=(pi*.5,0,0)
cam.data.type='ORTHO';cam.data.ortho_scale=2.49
chars=bpy.data.collections.new('人物源')
for o in list(sc.objects):
    if o.type in ('ARMATURE','MESH'):chars.objects.link(o)
def add(o):sc.collection.objects.link(o);return o
def instance(tr):
    inst=add(bpy.data.objects.new('视角',None))
    inst.instance_type='COLLECTION';inst.instance_collection=chars;inst.matrix_world=tr
# Original is rendered on the left. An instance mirrors the same animated rig in a rear view.
rig.location.x=-.61;rig.rotation_euler.z=radians(-22.)
right=Matrix.Translation((.61,0,.54))@Matrix.Rotation(radians(-10),4,'X')@Matrix.Rotation(radians(167),4,'Z')@Matrix.Translation((0,0,-.54))
bpy.context.view_layer.update();instance(right@rig.matrix_world.inverted())
def col(hex):
    return tuple((int(hex[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1.,)
mats={}
for tag,hex in [('navy','302640'),('white','ffffff'),('hair','007976'),('hem','aa3e60'),('line','eae7ef'),('label','70667f'),('link','9c8a9a')]:
    m=bpy.data.materials.new(tag);m.use_nodes=True;nodes=m.node_tree.nodes
    nodes.clear();e=nodes.new('ShaderNodeEmission');o=nodes.new('ShaderNodeOutputMaterial')
    e.inputs[0].default_value=col(hex);m.node_tree.links.new(e.outputs[0],o.inputs[0]);mats[tag]=m
def mesh(points,c):
    m=bpy.data.meshes.new('图形');m.from_pydata([(x,0,z) for x,z in points],[],[list(range(len(points)))])
    m.materials.append(mats[c]);return add(bpy.data.objects.new(c,m))
def bar(c,width):
    return mesh([(0,-width),(1,-width),(1,width),(0,width)],c)
def dot(c,r):return mesh([(r*cos(i*pi/16),r*sin(i*pi/16)) for i in range(32)],c)
reg=bpy.data.fonts.load('C:/Windows/Fonts/msyh.ttc')
bold=bpy.data.fonts.load('C:/Windows/Fonts/msyhbd.ttc')
def label(txt,x,z,c='navy',h=.043,b=True):
    t=bpy.data.curves.new('标注','FONT');t.body=txt;t.size=h;t.font=bold if b else reg;t.align_x='CENTER';t.align_y='CENTER'
    t.materials.append(mats[c]);ob=add(bpy.data.objects.new(txt,t));ob.location=(x,-1.5,z);ob.rotation_euler.x=pi/2
sep=bar('line',.001);sep.rotation_euler.y=-pi/2;sep.scale.x=1.19;sep.location=(0,-1,-.04)
label('菲比啾比    /    衣发物理',-.61,1.157,h=.047)
label('侧前视角     ·     动作与碰撞',-.61,-.071,'label',.036,False)
label('长发     5 × 3',.39,1.157,'hair',.044)
label('衣摆     8 区',.83,1.157,'hem',.044)
label('背面视角     ·     骨骼实时位置',.61,-.071,'label',.036,False)
joints=[(n,False) for n in j.DYN]+[(h[0],True) for h in j.H]+[(n,True) for n in j.S]
segments=[]
for n in j.DYN:
    c='hair' if n in j.HAIR else 'hem'
    segments.append((n,[bar('white',.008),bar(c,.0045)]))
markers=[]
for n,root in joints:
    c='hair' if n in j.HAIR else 'hem'
    markers.append((n,root,[dot('white',.016),dot(c,.0125),dot('white',.005)]))
for fr in range(1,145):
    sc.frame_set(fr)
    for n,obs in segments:
        a,b=right@rig.pose.bones[n].head,right@rig.pose.bones[n].tail
        d=b-a
        for z,o in enumerate(obs):
            o.location=(a.x,-.7-.01*z,a.z)
            o.rotation_euler.y=-atan2(d.z,d.x);o.scale.x=(d.x**2+d.z**2)**.5
            for path in ('location','rotation_euler','scale'):o.keyframe_insert(path,frame=fr)
    for n,root,obs in markers:
        p=right@(rig.pose.bones[n].head if root else rig.pose.bones[n].tail)
        for z,o in enumerate(obs):
            o.location=(p.x,-.8-.01*z,p.z);o.keyframe_insert('location',frame=fr)
sc.frame_set(67)
sc.render.filepath=str(out/'02_长发与衣摆分区.png')
bpy.ops.render.render(write_still=True)
if 'movie' in sys.argv:
    sc.render.image_settings.file_format='FFMPEG'
    sc.render.ffmpeg.format='MPEG4';sc.render.ffmpeg.codec='H264'
    sc.render.ffmpeg.constant_rate_factor='PERC_LOSSLESS'
    sc.render.ffmpeg.ffmpeg_preset='GOOD'
    sc.render.ffmpeg.audio_codec='NONE'
    sc.render.filepath=str(out/'03_双视角物理演示.mp4')
    sc.render.use_file_extension=False
    bpy.ops.render.render(animation=True)

