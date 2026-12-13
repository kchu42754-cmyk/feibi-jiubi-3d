# SPDX-License-Identifier: GPL-3.0-or-later
# Code only. Artwork and other project assets are separately licensed. See LICENSE and NOTICE.md.
# Presentation and export
col=collection('90  •  取景机位')
sc.render.engine='BLENDER_EEVEE_NEXT'
sc.eevee.taa_render_samples=8 if TEST else 48
sc.render.filter_size=.92
sc.render.film_transparent=True
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
sc.world=bpy.data.worlds.new('Cream Studio')
sc.world.color=(1,1,1)
sc.render.resolution_percentage=100
sc.render.use_file_extension=True
def camera(name,angle,elevation,width,target=(0,0,.535)):
    a=radians(angle);b=radians(elevation)
    camera=bpy.data.cameras.new(name)
    cm=bpy.data.objects.new(name,camera);col.objects.link(cm)
    camera.type='ORTHO';camera.ortho_scale=width
    cm.location=Vector(target)+Vector((sin(a)*cos(b),-cos(a)*cos(b),sin(b)))*4.6
    cm.rotation_euler=(Vector(target)-cm.location).to_track_quat('-Z','Y').to_euler()
    return cm
cams=[camera("01 • 正面",0,0,1.235),camera("02 • 侧面",90,0,1.235,(0,.037,.535)),camera("03 • 背面",180,0,1.235),camera("04 • 斜侧",26,4,1.235),camera("05 • 另一侧",-53,3,1.235)]
def render(cam,file,w,h):
    sc.camera=cam;sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.render.filepath=str(file)
    bpy.ops.render.render(write_still=True)
if TEST and 'hem' in ARGS:
    sc.eevee.taa_render_samples=12
    expression(3);hat_on(False)
    for i,(angle,elevation,sz,tgt,w,h) in enumerate([
        (10,-79,.915,(-.016,.021,.447),862,680),
        (0,0,.56,(0,0,.21),748,484),
        (32,-24,.688,(0,0,.21),740,492),
        (86,-11,.64,(0,.087,.19),694,426),
        (0,-89.95,.539,(0,0,.2),628,464),
        (-55,-49,.54,(0,0,.2),610,460)]):
        render(camera('检视',angle,elevation,sz,tgt),QA/('hem%d.png'%i),w,h)
    expression(0);hat_on(True)
    exec((DIR/'05_制作脚本'/'pose.py').read_text(encoding='utf-8-sig'))
elif TEST and 'pout' in ARGS:
    expression(3);hat_on(False)
    sc.eevee.taa_render_samples=18
    render(cams[0],QA/'pout.png',665,798)
    render(camera('近景',0,0,.545,(0,0,.576)),QA/'poutFace.png',900,542)
    render(camera('斜侧',-17,3,.655,(0,0,.575)),QA/'poutAngle.png',740,480)
    hat_on(True)
    render(cams[3],QA/'poutHat.png',630,756)
    expression(0)
elif TEST:
    if 'detail' in ARGS:
        sc.eevee.taa_render_samples=16
        for i,(a,sz,tg) in enumerate([(0,.49,(0,0,.22)),(26,.56,(-.09,0,.67)),(0,.44,(0,0,.55)),(90,.55,(0,.127,.345))]):
            render(camera('校样',a,0,sz,tg),QA/('crop%d.png'%i),1050,890)
    exec((DIR/'05_制作脚本'/'pose.py').read_text(encoding='utf-8-sig'))
    for i in range(1,len(faces)):
        expression(i)
        render(cams[0],QA/('face%d.png'%i),720,864)
    expression(0)
    hat_on(False)
    render(cams[0],QA/'plain.png',720,864)
    render(cams[3],QA/'plain3.png',720,864)
    render(cams[1],QA/'plain1.png',720,864)
    render(cams[2],QA/'plain2.png',720,864)
    hat_on(True)
    for i in range(5):
        render(cams[i],QA/('v%d.png'%i),720,864)


if not TEST:
    sc.name='菲比啾比 • 角色'
    modeldir=DIR/'03_通用模型'
    outdir=DIR/'04_预览'
    sc.camera=cams[0]
    sc.render.resolution_x=1800;sc.render.resolution_y=2160
    sc.render.filepath='//../04_预览/菲比啾比_重渲.png'
    sc.render.image_settings.color_mode='RGBA'
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.view_layer.update()
    for scr in bpy.data.screens:
        for a in scr.areas:
            if a.type=='VIEW_3D':
                sp=a.spaces.active
                sp.region_3d.view_distance=1.87
                sp.region_3d.view_location=(0.,0.,.52)
                sp.region_3d.view_rotation=cams[0].rotation_euler.to_quaternion()
                sp.region_3d.view_perspective='ORTHO'
                sp.overlay.show_overlays=False
                sp.shading.type='SOLID'
                sp.shading.light='FLAT'
                sp.shading.color_type='VERTEX'
                sp.shading.show_backface_culling=True
                sp.shading.background_type='VIEWPORT'
                sp.shading.background_color=(.77,.79,.86)
                sp.shading.show_object_outline=False
                sp.clip_start=.001
                sp.clip_end=100
    root['角色名称']='菲比啾比'
    root['显示模式']='平直光照、顶点色、背面剔除。渲染推荐 EEVEE。'
    root['设计说明']='同一角色，四种表情与两种帽饰组合。从顶部场景菜单选择组合。'
    notes=bpy.data.texts.new('请先阅读.txt')
    notes.write('菲比啾比  |  精修版\n\n用顶部场景菜单切换表情和帽饰，共八个组合。第九个场景是独立静态舞姿。公用部件在这些场景中共享，编辑一处会影响其余组合。\n模型自带顶点配色和单面描边，渲染使用 EEVEE。修改网格形状时请同步调整其描边子物体。\n五个标准机位和俯视、衣摆机位可供选择。选中机位，按 Ctrl + 小键盘 0 切换，再按 F12 渲染。\n')
    vars_only=faces+[dome,hatcoll,tuftcoll]
    shared=[c for c in sc.collection.children if c not in vars_only]
    extra=camera('06 • 俯视星徽',-25,26,1.37)
    hemcam=camera('07 • 衣摆',10,-79,.95,(-.016,.021,.447))
    for cc in vars_only:
        cc.hide_render=False;cc.hide_viewport=False
    bpy.context.view_layer.update()
    import runpy
    runpy.run_path(str(DIR/'05_制作脚本'/'viewer.py'))['make_viewer'](DIR,shared,faces,[hatcoll,tuftcoll],dome)
    for cc in vars_only:
        sc.collection.children.unlink(cc)
    def options(k):
        return shared+[faces[k%4]]+([hatcoll,tuftcoll] if k<4 else [dome])
    def configure(ss):
        ss.render.engine='BLENDER_EEVEE_NEXT';ss.eevee.taa_render_samples=48;ss.render.filter_size=.92
        ss.view_settings.view_transform='Standard';ss.view_settings.look='None'
        ss.world=sc.world;ss.unit_settings.system='METRIC';ss.unit_settings.length_unit='MILLIMETERS'
        ss.render.resolution_x=1800;ss.render.resolution_y=2160;ss.render.resolution_percentage=100
        ss.render.film_transparent=True;ss.render.image_settings.file_format='PNG';ss.render.image_settings.color_mode='RGBA'
        ss.render.filepath='//../04_预览/菲比啾比_重渲.png'
        ss.camera=cams[0]
    looks=[]
    for k in range(8):
        nm='%02d  •  '%(k+1)+('戴帽  ' if k<4 else '摘帽  ')+facenames[k%4]
        ss=bpy.data.scenes.new(nm) if k else sc
        ss.name=nm
        for cc in options(k):
            if cc.name not in ss.collection.children:ss.collection.children.link(cc)
        configure(ss);looks.append(ss)
    bpy.context.window.scene=sc
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active=root;root.select_set(True)
    exec((DIR/'05_制作脚本'/'pose.py').read_text(encoding='utf-8-sig'))
    bpy.ops.wm.save_as_mainfile(filepath=str(DIR/'02_工程'/'菲比啾比_精修.blend'),compress=True)
    def glb(ss,name):
        bpy.context.window.scene=ss;bpy.context.view_layer.update()
        bpy.ops.export_scene.gltf(filepath=str(modeldir/name),use_active_scene=True,use_visible=True,
            export_format='GLB',export_animations=False,export_cameras=False,export_lights=False,
            export_yup=True,export_apply=True,export_materials='EXPORT',export_vertex_color='ACTIVE',
            export_normals=True,export_texcoords=False,export_extras=False)
        print('EXPORT OK',name,len([ob for ob in ss.objects if ob.type=='MESH']))
    if 'pout' not in ARGS:
        glb(sc,'菲比啾比_精修.glb')
        glb(looks[4],'菲比啾比_摘帽.glb')
    glb(looks[3],'菲比啾比_气鼓鼓_戴帽.glb')
    glb(looks[7],'菲比啾比_气鼓鼓_摘帽.glb')
    bpy.context.window.scene=sc
    if 'preview' in ARGS:
        if 'pout' not in ARGS:
            for i,nm in enumerate(['01_正面','02_侧面','03_背面','04_斜前','05_另一侧']):
                render(cams[i],outdir/(nm+'.png'),1800,2160)
            render(extra,outdir/'06_俯视.png',1800,2160)
            render(camera('面部特写',0,0,.702,(0,0,.676)),outdir/'12_面部特写.png',2592,2160)
            render(camera('衣饰特写',0,0,.566,(0,0,.236)),outdir/'13_衣饰特写.png',2448,2160)
            bare=looks[4]
            bare.render.filepath=str(outdir/'11_摘帽正面.png')
            bpy.ops.render.render(write_still=True,scene=bare.name)
        for k,f in [(7,'14_气鼓鼓_摘帽'),(3,'15_气鼓鼓_戴帽')]:
            looks[k].render.filepath=str(outdir/(f+'.png'))
            bpy.ops.render.render(write_still=True,scene=looks[k].name)
        bpy.context.window.scene=sc
        # Separate scene for contact sheets. No backgrounds or stand-ins in model exports.
        def staging():
            stage=bpy.data.scenes.new('图册')
            configure(stage)
            stage.world=sc.world.copy()
            stage.world.use_nodes=True
            bg=stage.world.node_tree.nodes.get('Background')
            bg.inputs[0].default_value=(1,1,1,1);bg.inputs[1].default_value=1
            stage.render.film_transparent=False
            bpy.context.window.scene=stage
            return stage
        def place(stage,k,x,z,az=0,tilt=0):
            for cc in options(k):
                if cc==col:continue
                inst=bpy.data.objects.new('视图',None)
                stage.collection.objects.link(inst)
                inst.instance_type='COLLECTION';inst.instance_collection=cc
                inst.rotation_euler=(0,radians(tilt),radians(-az));inst.location=(x,0,z)
        def sheet(stage,file,width,w,h,center=.535):
            ca=camera('排版',0,0,width,(0,0,center))
            stage.collection.objects.link(ca)
            stage.camera=ca;stage.render.resolution_x=w;stage.render.resolution_y=h
            stage.render.filepath=str(outdir/file)
            bpy.ops.render.render(write_still=True)
            bpy.context.window.scene=sc
        if 'pout' not in ARGS:
            stage=staging()
            for s,az in [(-1,90),(0,0),(1,180)]:
                place(stage,0,s*.925-(.034 if s==-1 else 0),0,az)
            sheet(stage,'00_菲比啾比_三视图.png',2.868,4302,1980)
        stage=staging()
        for k in range(8):
            place(stage,k,((k%4)-1.5)*.922,0 if k<4 else -1.132)
        sheet(stage,'07_表情与帽饰.png',3.82,4584,2856,-.028)

        stage=staging()
        place(stage,7,0,0)
        sheet(stage,'16_气鼓鼓_面部特写.png',.687,2472,1656,.614)
        stage=staging()
        place(stage,7,0,0)
        stage.collection.objects.link(hemcam)
        stage.camera=hemcam
        stage.render.resolution_x=2240;stage.render.resolution_y=1792
        stage.render.filepath=str(outdir/'18_衣摆_同角度.png')
        bpy.ops.render.render(write_still=True)
        bpy.context.window.scene=sc
        stage=staging()
        from mathutils import Matrix
        # Isolated clothing for checking the rolled hem with no other surfaces in front.
        for x,az,el in [(-.255,9,-6),(.255,-24,-54)]:
            rot=Matrix.Rotation(radians(el),4,'X')@Matrix.Rotation(radians(-az),4,'Z')
            place_matrix=Matrix.Translation((x,0,.285))@rot@Matrix.Translation((0,0,-.285))
            for cc in shared:
                if not cc.name.startswith(('05  ','07  ')):continue
                inst=bpy.data.objects.new('单独检视衣摆',None)
                stage.collection.objects.link(inst)
                inst.instance_type='COLLECTION';inst.instance_collection=cc
                inst.matrix_world=place_matrix
        sheet(stage,'19_白袍_折边与内衬.png',1.064,3192,1440,.28)
        earlier=QA/'pout_before'/'菲比啾比_精修.blend'
        if earlier.is_file():
            with bpy.data.libraries.load(str(earlier),link=False) as (srcdata,destdata):
                destdata.collections=[nm for nm in srcdata.collections if nm.startswith('01D')]
            previous=destdata.collections[0]
            stage=staging()
            for dx,expression_mesh in [(-.375,previous),(.375,faces[3])]:
                for cc in [dome,expression_mesh]+[v for v in shared if v!=col]:
                    inst=bpy.data.objects.new('对照',None)
                    stage.collection.objects.link(inst)
                    inst.instance_type='COLLECTION';inst.instance_collection=cc
                    inst.location=(dx,0,0)
            sheet(stage,'17_气鼓鼓_调整前后.png',1.486,3715,1450,.684)

