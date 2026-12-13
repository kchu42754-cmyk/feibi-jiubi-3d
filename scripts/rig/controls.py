# SPDX-License-Identifier: GPL-3.0-or-later
# Code only. Artwork and other project assets are separately licensed. See LICENSE and NOTICE.md.
# Lightweight wire controls drawn in armature space. These meshes never render.
groups=[arm.collections.new(s) for s in ('01  主控与身体','02  手脚目标 IK','03  头发与衣饰','04  肘膝方向','05  四肢旋转 FK','06  颈部','07  重心与躯干','08  扭转与肩膀','09  手套和脚趾','10  双眼与刘海','11  分区长发','12  分区衣摆与挂件')]
palette={'center':(.99,.65,.08),'L':(.08,.52,1.),'R':(1.,.18,.32),'secondary':(.23,.78,.49),'head':(.63,.30,.95)}
def ring(center,w,h,plane='XZ',power=1.,n=56):
    def q(x):return math.copysign(abs(x)**power,x)
    paths=[]
    for j in range(n):
        a=j*tau/n;u=w*q(cos(a));v=h*q(sin(a))
        paths.append(Vector(center)+Vector((u,0,v) if plane=='XZ' else (u,v,0) if plane=='XY' else (0,u,v)))
    return paths
def control(name,cc,col,paths,loc=False,rot=True,width=2.4):
    b=arm.bones[name];p=pb[name]
    groups[cc].assign(b)
    p.lock_location=(not loc,)*3;p.lock_rotation=(not rot,)*3
    p.lock_scale=(name not in ('Root','Chest','Head','Hips','Hat'),)*3
    b.color.palette='CUSTOM'
    b.color.custom.normal=palette[col]
    b.color.custom.select=(1.,.84,.21)
    b.color.custom.active=(1.,.99,.68)
    if paths:
        v=[];e=[]
        m=b.matrix_local.to_3x3().inverted()
        for path in paths:
            off=len(v)
            for j,pt in enumerate(path):
                v.append(tuple(m@V(pt)))
                e.append((off+j,off+(j+1)%len(path)))
        mesh=bpy.data.meshes.new('Shape / '+name)
        mesh.from_pydata(v,e,[]);mesh.update()
        widget=bpy.data.objects.new('WGT • '+name,mesh)
        widget.hide_render=True
        p.custom_shape=widget;p.use_custom_shape_bone_size=False
        p.custom_shape_wire_width=width
control('Root',0,'center',[ring((0,0,-15),293,197,'XY'),ring((0,0,-16),270,13,'XZ',.75),
                           [(-32,-185,-15),(0,-237,-15),(32,-185,-15)]],True,True,3.)
control('Hips',0,'center',[ring((0,0,0),146,36,'XZ',.65),ring((0,0,0),145,130,'XY')],True)
control('Chest',0,'center',[ring((0,0,40),115,46,'XZ',.7),ring((0,0,40),115,99,'XY')])
control('Head',0,'head',[ring((0,0,224),351,277,'XZ',.85),ring((0,0,214),348,284,'XY'),
                            [(-24,0,501),(0,0,526),(24,0,501),(0,0,478)]],False,True,2.)
control('Neck',5,'center',[ring((0,0,25),62,27)])
control('Hat',2,'secondary',[ring((0,0,208),246,27),ring((0,0,205),243,149,'XY')],True)
for k,r in [('Hair.A',91),('Hair.B',69),('Hem',87),('Scarf',24),('Sash',28),('Charm',19)]:
    c=(arm.bones[k].tail_local-arm.bones[k].head_local)*1000
    if k.startswith('Hair'):
        pos=Vector((0,c.y,c.z*.7))
        curves=[ring(pos+Vector((s*302,0,0)),33,r*.62) for s in (-1,1)]
    elif k=='Hem':
        curves=[ring((0,0,-155),165,29),ring((0,0,-155),165,139,'XY')]
    else:curves=[ring(c,r,r*.93,'XZ',1.,4)]
    control(k,2,'secondary',curves,False,True,1.9)
for s,d in sides:
    col=d[-1]
    control('HandIK'+d,1,col,[ring((s*4,0,-15),55,59,'XZ',.77),ring((s*4,0,-15),55,49,'XY')],True)
    control('FootIK'+d,1,col,[ring((0,-12,-3),58,43,'XZ',.56),ring((0,-12,-3),58,87,'XY',.63)],True)
    for name in ['Elbow','Knee']:
        control(name+d,3,col,[ring((0,0,0),24,24,'XZ',1.,4),ring((0,0,0),24,24,'YZ',1.,4)],True,False)
    for name in ['Arm','Forearm','Hand','Thigh','Shin','Foot']:
        control(name+d,4,col,[])
for n,r in [('Center',198),('Groove',177),('Spine',112),('UpperChest',99)]:
    control(n,6,'center',[ring((0,0,0),r,16),ring((0,0,0),r,r*.8,'XY')],n in ['Center','Groove'])
control('Eyes',9,'head',[ring((0,0,0),207,87,'XZ',.68)])
control('Fringe',9,'secondary',[ring((0,0,-65),69,23)])
for s,d in sides:
    for n in ['Shoulder','ArmTwist','ForearmTwist','ThighTwist','ShinTwist']:
        control(n+d,7,d[-1],[])
    for n in ['Thumb','Fingers','Toes']:
        control(n+d,8,d[-1],[])
    control('Eye'+d,9,d[-1],[ring((s*107,-249,0),69,70)])
    control('Temple'+d,9,'secondary',[])
    for j in ['Inner','Outer']:
        for k in range(1,4):control('Hair.'+j+str(k)+d,10,d[-1],[])
control('Hair.Tip',10,'secondary',[])
for k in range(8):control('Hem.%02d'%(k+1),11,'secondary',[])
for n in ['Charm.End','Scarf.End','Sash.End']:control(n,11,'secondary',[])
assert all(b.collections for b in arm.bones)
for cc in groups[2:]:cc.is_visible=False
bpy.context.view_layer.objects.active=rig
rig.select_set(True)
for s in bpy.data.screens:
    for area in s.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active
            sp.overlay.show_overlays=True
            sp.overlay.show_floor=False
            sp.overlay.show_axis_x=False;sp.overlay.show_axis_y=False
            sp.overlay.show_cursor=False;sp.overlay.show_extras=False
            sp.overlay.show_relationship_lines=False
            sp.overlay.show_outline_selected=False
            sp.overlay.show_object_origins=False
            sp.overlay.show_bones=True
            sp.shading.type='SOLID';sp.shading.color_type='VERTEX';sp.shading.light='FLAT'
            sp.shading.show_backface_culling=True
            sp.shading.background_type='VIEWPORT';sp.shading.background_color=(.64,.66,.73)
            sp.region_3d.view_distance=1.97
            sp.region_3d.view_location=(0.,0.,.532)
            sp.region_3d.view_rotation=sc.camera.rotation_euler.to_quaternion()
            sp.region_3d.view_perspective='ORTHO'
        if area.type=='PROPERTIES':
            try:area.spaces.active.context='OBJECT'
            except:pass
for p in pb:p.bone.select=False
arm.bones.active=arm.bones['Head']
pb['Head'].bone.select=True
rig['说明']='选中骨架，在「对象属性 → 自定义属性」调整表情与帽饰。'
notes=bpy.data.texts.new('先读我 · 骨骼操作.txt')
notes.write("""菲比啾比    /    角色绑定
在姿态模式中选中线框操作。用视口右上角的叠加层开关隐藏控件。
金色底圈 Root 控制整个人物。腰部 Hips 用 G 移动重心，Chest 与紫色 Head 用 R 旋转。
红色为角色右侧，蓝色为左侧。手、脚目标用 G 移动，R 旋转腕部和脚掌。
点开骨架数据属性中的骨骼集合。默认只显示 01、02 两组。
07 为重心、律动和脊柱。08 分开调整肩、上下臂和腿部扭转，按 R Y Y 沿骨骼长轴旋转。
09 可弯拇指、收拢手套及抬脚尖。10 为眼睛与刘海，双眼转向宜在 3° 内。
11 长发按左中右共五列、每列三节拆分。中间列控制整体，另四列可叠加局部偏移。
12 可微调八片衣摆和三处挂件的末端。衣发没有自动碰撞，极端姿势请手调。
对象属性的自定义属性可以切换帽子和表情。0 微笑，1 星星眼，2 闭眼笑，3 气鼓鼓。
调节眨眼、视线左右、视线上下、张嘴。将鼠标悬停在属性上按 I 插入关键帧。
手脚分侧支持 IK/FK。默认 1 为 IK，0 为 FK。转换前需要手工匹配旋转，避免跳变。
选中的骨骼可按 Alt+G、Alt+R、Alt+S 复位。切换到动作示范工程，按空格播放。
""")
update()

