# SPDX-License-Identifier: GPL-3.0-or-later
# Code only. Artwork and other project assets are separately licensed. See LICENSE and NOTICE.md.
# A single static gesture from the opening of the first reference.
# Linked head and tunic meshes; bent sleeves follow 3D elbow and wrist curves.
def make_pose():
    global col,grp
    oldcol,oldgrp=col,grp
    gesture=bpy.data.scenes.new('09  •  舞姿  举手歪头')
    if not TEST:configure(gesture)
    else:
        gesture.render.engine='BLENDER_EEVEE_NEXT';gesture.eevee.taa_render_samples=6
        gesture.view_settings.view_transform='Standard';gesture.world=sc.world
        gesture.render.film_transparent=True
    col=bpy.data.collections.new('09  •  举手歪头')
    gesture.collection.children.link(col)
    grp=empty('舞姿  /  总控')
    # Y is the axis of the in-frame roll. Tilt the face and shift weight to one leg.
    def pivot(pt,axis,degree):
        v=Vector(pt)
        return Matrix.Translation(v)@Matrix.Rotation(radians(degree),4,axis)@Matrix.Translation(-v)
    neck=pivot((0,0,.435),'Y',8.2)@pivot((0,0,.435),'Z',-4.2)
    neck=Matrix.Translation((-.025,0,.008))@neck
    torso=pivot((0,0,.205),'Y',4.5)
    bpy.context.view_layer.update()
    for ob in list(sc.objects):
        if ob.type!='MESH':continue
        cc=ob.users_collection[0]
        if cc.hide_render:continue
        if ob.name.startswith(('圆肩','连指','拇指','蓝绶带')):continue
        mo=ob.copy()
        mo.name="举手 | "+ob.name
        m=ob.matrix_world.copy()
        mo.parent=grp
        if cc.name.startswith(('01','02','03','04')):
            m=neck@m
        elif ob.name.startswith('短袜'):
            if '.L' in ob.name:
                m=Matrix.Translation((.012,-.012,.025))@pivot((.064,0,.16),'Y',-9)@pivot((0,0,.16),'X',-12)@m
            else:m=pivot((-.064,0,.16),'Y',4)@m
        else:m=torso@m
        mo.matrix_world=m;col.objects.link(mo)
    for s in (-1,1):
        path=[(s*x,y,r+s*11,w) for x,y,r,w in [(48,1,894,25),(90,-9,906,36),(130,-38,923,37),(168,-90,925,38),(187,-149,903,40),(198,-185,866,42),(202,-203,838,45),(203,-208,829,44)]]
        def cuffpaint(p,n,c,idx,first):
            h=first//36
            colr=c[idx]
            colr[(h>=31)&(h<37)|(h>=110)&(h<117)|(h>=130)]=rgb(ink)
            return colr
        stroke(symmetric('举手 | 袖',s),path,white,7.,steps=20,seg=36,stripes=cuffpaint)
        ball(symmetric('举手 | 手套',s),s*203,-220,818+11*s,41,40,45,coffee,6.3)
        ball(symmetric('举手 | 拇指',s),s*173,-239,819+11*s,15,16,18,coffee,3.7)
    cc=camera('舞姿 • 取景',0,1,1.268,(.015,0,.535))
    gesture.camera=cc
    gesture.render.resolution_x=1800;gesture.render.resolution_y=2160
    gesture.render.image_settings.color_mode='RGBA'
    gesture.render.resolution_percentage=100
    col,grp=oldcol,oldgrp
    bpy.context.window.scene=sc
    return gesture
dance=make_pose()
if TEST or 'preview' in ARGS:
    dance.render.filepath=str(QA/'pose.png' if TEST else DIR/'04_预览'/'08_举手歪头.png')
    if TEST:dance.render.resolution_percentage=40
    bpy.ops.render.render(write_still=True,scene=dance.name)
    bpy.context.window.scene=sc

