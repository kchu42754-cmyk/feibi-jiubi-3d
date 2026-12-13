# SPDX-License-Identifier: GPL-3.0-or-later
# Code only. Artwork and other project assets are separately licensed. See LICENSE and NOTICE.md.
"""Jubi secondary motion. Run once from the text editor to load the sidebar.
All units in metres. This module only registers a panel for the current session.
"""
import bpy, math, json
from mathutils import Vector, Matrix, Quaternion
from math import sin,cos,pi,exp,radians,acos
from pathlib import Path
H=[[f'Hair.Outer{i}.R' for i in (1,2,3)],[f'Hair.Inner{i}.R' for i in (1,2,3)],
    ['Hair.A','Hair.B','Hair.Tip'],[f'Hair.Inner{i}.L' for i in (1,2,3)],[f'Hair.Outer{i}.L' for i in (1,2,3)]]
S=['Hem.%02d'%i for i in range(1,9)]
HAIR=sum(H,[])
DYN=HAIR+S
PREVIEW='物理 | 碰撞体预览'
# Anatomical collision capsules, specified in armature rest space (mm).
# An endpoint pair coinciding in space gives a sphere.
def collision_shapes(arm):
    coll=[]
    def cap(name,b,a,z,r,mask=3):
        coll.append((name,b,Vector(a)*.001,Vector(z)*.001,r*.001,mask))
    cap('上背','Chest',(0,0,396),(0,0,338),83,1)
    cap('后腰','Spine',(0,0,311),(0,0,261),98,1)
    cap('胯部','Hips',(0,0,246),(0,0,209),113,1)
    for side,label in [('.L','左'),('.R','右')]:
        for n,title,r,t1,t2 in [('Arm','上臂',40,.08,.96),('Forearm','前臂',44,.0,1.),('Hand','手套',38,.18,.86),
                                ('Thigh','大腿',52,.0,1.),('Shin','小腿',51,.0,.94),('Foot','鞋',46,.15,.95)]:
            b=arm.data.bones[n+side]
            correction=Vector((0,12,0)) if n=='Thigh' else Vector((0,0,0))
            cap(label+title,b.name,1000*b.head_local.lerp(b.tail_local,t1),1000*b.head_local.lerp(b.tail_local,t2)+correction,r)
    return coll
def radius(n):
    if n in S:return .016
    j,i=divmod(HAIR.index(n),3)
    return [[.039,.030,.029],[.055,.058,.053],[.069,.073,.068],[.055,.058,.053],[.039,.030,.029]][j][i]
def getrig(sc):
    return next((o for o in sc.objects if o.type=='ARMATURE' and all(n in o.pose.bones for n in DYN)),None)
SETTINGS=[
 ('发丝回弹',1.,.35,2.8,'增大数值，使发丝更快回到自然位置'),
 ('衣摆回弹',1.,.35,2.8,'增大数值，使衣摆更快回到自然位置'),
 ('阻尼',1.,.48,2.,'增大数值，减少回摆'),
 ('碰撞间距',3.,0.,12.,'碰撞体的额外间距，单位为毫米'),
 ('横风',0.,-5.,5.,'沿全局 X 轴的风力加速度，单位为米每二次方秒'),
 ('循环动作',False,None,None,'只用于首尾能接上的动作，预跑一轮后再缓存一轮'),
 ('身体碰撞',True,None,None,'使衣发避让躯干、四肢和地面，衣摆与头发也互相避让'),
 ('地面高度',0.,-50.,50.,'全局地面 Z 坐标，单位为米'),
 ('模拟子步',4,2,10,'单帧内部积分步数，快动作可调高')]
def init(arm):
    for name,v,lo,hi,hint in SETTINGS:
        if name not in arm:arm[name]=v
        ui=arm.id_properties_ui(name)
        if lo is not None:ui.update(min=lo,max=hi,soft_min=lo,soft_max=hi,description=hint,default=v)
        else:ui.update(description=hint,default=v)
def wire(arm,sc):
    cc=bpy.data.collections.new(PREVIEW);sc.collection.children.link(cc)
    cc.hide_render=True
    def guide(label,bone,a,b,r,color):
        c=bpy.data.curves.new(label,'CURVE');c.dimensions='3D';c.resolution_u=1
        ob=bpy.data.objects.new(label,c);cc.objects.link(ob)
        ob.parent=arm;ob.parent_type='BONE';ob.parent_bone=bone
        ob.show_in_front=True;ob.hide_render=True;ob.hide_select=True;ob.color=(*color,1.)
        rest=arm.data.bones[bone]
        ob.matrix_basis=Matrix.Translation(Vector((0,-rest.length,0)))@rest.matrix_local.inverted()
        k=(b-a).normalized() if (b-a).length>1e-6 else Vector((0,0,1))
        u=k.orthogonal().normalized();v=k.cross(u)
        def path(pts):
            spl=c.splines.new('POLY');spl.points.add(len(pts)-1)
            for point,x in zip(spl.points,pts):point.co=(*x,1)
            spl.use_cyclic_u=True
        for mid in ([a,b] if (a-b).length>1e-5 else [a]):
            path([mid+r*(u*cos(i*pi/16)+v*sin(i*pi/16)) for i in range(32)])
        for e in [u,v]:
            path([a+r*(e*cos(i*pi/16)-k*sin(i*pi/16)) for i in range(17)]+[b+r*(-e*cos(i*pi/16)+k*sin(i*pi/16)) for i in range(17)])
    for name,bone,a,b,r,mask in collision_shapes(arm):guide(name,bone,a,b,r,(1.,.18,.07))
    for n in DYN:
        a=arm.data.bones[n].tail_local
        guide('模拟点 '+n,n,a,a,radius(n),(.01,.6,.92) if n in HAIR else (.1,.82,.35))
    cc.hide_viewport=True
def active_constraints(arm,state):
    for n in HAIR:
        for c in arm.pose.bones[n].constraints:
            if c.name=='跟随中间发束':c.mute=not state
def clamp(x,a,b):return min(b,max(a,x))
down=Vector((0,0,-1))
def segment(p,a,ab,inv):
    return p-(a+ab*clamp((p-a).dot(ab)*inv,0.,1.))
def aim(d,orig,length,limit):
    if d.length_squared<1e-15:return orig*length
    d=d.normalized()
    z=orig.dot(d)
    if z<limit[0]:
        n=d-orig*z
        if n.length_squared<1.e-14:n=orig.orthogonal()
        d=orig*limit[0]+n.normalized()*limit[1]
    return d*length
class Simulation:
    def __init__(self,sc,arm):
        self.sc=sc;self.arm=arm;self.caps=collision_shapes(arm)
        self.gap=arm['碰撞间距']*.001
        self.enabled=bool(arm['身体碰撞'])
        self.wind=arm['横风'];self.floor=arm['地面高度'];self.loop=arm['循环动作']
        self.settings={k:arm[k] for k,*_ in SETTINGS}
        fps=sc.render.fps/sc.render.fps_base
        self.steps=max(int(arm['模拟子步']),math.ceil(80/fps))
        self.dt=1./(fps*self.steps)
        self.bodies={b for _,b,*_ in self.caps}|{'Head','Hem'}
        self.frames=range(sc.frame_start,sc.frame_end+1)
        self.rest={n:arm.data.bones[n].matrix_local.inverted() for n in self.bodies}
        self.vec=[];self.restq=[];self.root=[];self.parent=[];self.limits=[];self.rr=[]
        self.k=[];self.drag=[]
        for i,n in enumerate(DYN):
            b=arm.data.bones[n]
            d=b.tail_local-b.head_local
            self.vec.append(d)
            self.restq.append(b.matrix_local.to_quaternion())
            self.root.append(b.head_local.copy())
            self.parent.append(i-1 if i<15 and i%3!=0 else None)
            deg=radians([24,24,28][i%3] if i<15 else 32)
            self.limits.append((cos(deg),sin(deg)))
            self.rr.append(radius(n))
            self.k.append(([150,168,178][i%3]*arm['发丝回弹'] if i<15 else 310*arm['衣摆回弹']))
            self.drag.append(exp(-self.dt*(10.3 if i<15 else 14.2)*arm['阻尼']))
        self.links=[(i,i+3) for i in range(12)]+[(15+i,15+((i+1)%8)) for i in range(8)]
        self.previous=None;self.contacts={};self.peaks={};self.pen=0.;self.worst=0.;self.maxshift=[0.,0.]
        self.motion=[];self.debug=[]
    def sample(self):
        # The whole character can move or rotate while the hair remains inertial.
        a=self.arm;size=a.matrix_world.to_scale()
        if min(size)<1.e-6 or max(size)-min(size)>.0005:raise ValueError('请先应用骨架的非均匀缩放。')
        self.scale=size.x
        m=Matrix.Scale(1./self.scale,4)@a.matrix_world
        out={}
        for b in self.bodies:
            x=m@a.pose.bones[b].matrix@self.rest[b]
            out[b]=(x.translation.copy(),x.to_quaternion().normalized())
        return out
    def step(self,first,second,blend,record):
        body={n:(t.lerp(second[n][0],blend),q.slerp(second[n][1],blend)) for n,(t,q) in first.items()}
        anchors=[];ref=[];dirs=[];lens=[];qs=[]
        for k in ['Head','Hem']:
            pos,rot=body[k]
            # Keep part of the head tilt, and let gravity pull the ends down.
            upright=(rot@down).rotation_difference(down)
            guide=Quaternion().slerp(upright,.58 if k=='Head' else .1)@rot
            for i in (range(15) if k=='Head' else range(15,23)):
                j=self.parent[i]
                a=pos+rot@self.root[i] if j is None else ref[j]
                anchors.append(a);qs.append(rot)
                d=guide@self.vec[i]
                ref.append(a+d);dirs.append(d.normalized());lens.append(d.length)
        if self.previous is None:
            self.previous=[p.copy() for p in ref];self.pos=[p.copy() for p in ref]
        p=[];dt=self.dt
        for i,x in enumerate(self.pos):
            # Semi-implicit damped Verlet, anatomical spring, gravity and optional wind.
            acc=(ref[i]-x)*self.k[i]+Vector((self.wind*(1 if i<15 else .58),0,-1.7 if i<15 else -1.1))
            p.append(x+(x-self.previous[i])*self.drag[i]+acc*(dt*dt))
        caps=[]
        if self.enabled:
            for name,b,a,z,r,mask in self.caps:
                origin,q=body[b];v=q@(z-a)
                caps.append((name,origin+q@a,v,1/max(v.length_squared,1.e-10),r+self.gap,mask))
        hits=set()
        def push(i):
            if not self.enabled:return
            kind=1 if i<15 else 2
            v=p[i]
            for name,a,ab,inv,r,mask in caps:
                if not (mask&kind):continue
                radius=self.rr[i]+r
                if (a-v).length_squared>(radius+ab.length)**2:continue
                diff=segment(v,a,ab,inv)
                if diff.length_squared>=radius**2:continue
                distance=diff.length
                if distance<1.e-8:diff=Vector((0,1,0))
                if record:
                    key=('发/' if i<15 else '摆/')+name
                    hits.add(key);self.peaks[key]=max(self.peaks.get(key,0.),radius-distance)
                v+=diff.normalized()*(radius-distance)
            h=self.floor/self.scale+self.rr[i]+self.gap
            if v.z<h:
                v.z=h
                if record:hits.add('地面')
        for iteration in range(5):
            # Constrain differential, rather than absolute, displacements to preserve the continuous cape.
            if iteration<4:
                for i,j in self.links:
                    gap=(p[j]-ref[j])-(p[i]-ref[i])
                    dist=gap.length;slack=.020 if i<15 else .013
                    c=gap*((.032 if i<15 else .045)+.24*max(0.,1.-slack/max(dist,1e-8)))
                    p[i]+=c;p[j]-=c
            for i,j in enumerate(self.parent):
                anchor=p[j] if j is not None else anchors[i]
                p[i]=anchor+aim(p[i]-anchor,dirs[i],lens[i],self.limits[i])
                if self.enabled:push(i)
            # One-way contact with the back of the moving skirt. Keep the skirt close to the hips.
            if self.enabled:
                for i in (1,2,4,5,7,8,10,11,13,14):
                    for j in (17,18,19,20,21):
                        g=p[i]-p[j]
                        r=self.rr[i]+self.rr[j]+self.gap
                        if g.length_squared<r*r:
                            if record:hits.add('发/衣摆')
                            p[i]+=g.normalized()*(r-g.length)
        for key in hits:self.contacts[key]=self.contacts.get(key,0)+1
        # Use a forward kinematic projection to keep every physical segment at its exact rest length.
        for i,j in enumerate(self.parent):
            a=p[j] if j is not None else anchors[i]
            p[i]=a+aim(p[i]-a,dirs[i],lens[i],self.limits[i])
        # Dissipate large impulses on teleports or severe overlap.
        self.previous=[v-(v-old).normalized()*min((v-old).length,dt*1.95) for old,v in zip(self.pos,p)]
        self.pos=p
        if record:
            for i,v in enumerate(p):
                self.maxshift[int(i>=15)]=max(self.maxshift[int(i>=15)],(v-ref[i]).length)
                for name,a,d,inv,r,mask in caps:
                    if mask&(1 if i<15 else 2):
                        res=r+self.rr[i]-segment(v,a,d,inv).length
                        if res>self.pen:self.pen=res;self.worst=(DYN[i],name)
        if not record:return
        rots=[];world=[]
        for i,n in enumerate(DYN):
            j=self.parent[i]
            a=anchors[i] if j is None else p[j]
            parent=qs[i] if j is None else world[j]
            diff=(parent@self.vec[i]).rotation_difference(p[i]-a)
            target=(diff@parent).normalized();world.append(target)
            basis=self.restq[i]
            local=(basis.inverted()@parent.inverted()@target@basis).normalized()
            rots.append(local.to_euler('XYZ'))
        self.motion.append(rots)
        self.debug.append([(x.x,x.y,x.z) for x in p])
    def solve(self):
        f0=self.sc.frame_current;cache=[]
        try:
            for frame in self.frames:
                self.sc.frame_set(frame);cache.append(self.sample())
            if not cache:raise ValueError('时间范围为空。')
            for _ in range(round(.5/self.dt)):self.step(cache[0],cache[0],1.,False)
            for rep in range(2 if self.loop else 1):
                for i,sample in enumerate(cache):
                    prev=cache[i-1] if i or self.loop else sample
                    for j in range(self.steps):
                        self.step(prev,sample,(j+1.)/self.steps,(rep==int(self.loop)) and j+1==self.steps)
            self.report={'frames':len(cache),'steps':self.steps,'contact_frames':self.contacts,'peak_correction_mm':{k:round(v*1000,3) for k,v in self.peaks.items()},'residual_mm':round(1000*self.pen,4),'closest':self.worst,'max_shift_mm':[round(1000*s,2) for s in self.maxshift]}
            print('SOLVER',self.report,flush=True)
        finally:self.sc.frame_set(f0)

def bake(sc,arm,archive=True):
    init(arm)
    anim=arm.animation_data_create()
    original=anim.action
    if any(not track.mute for track in anim.nla_tracks):raise ValueError('请先将 NLA 片段烘焙为活动动作，或暂时静音 NLA 轨道。')
    s=Simulation(sc,arm)
    s.solve()
    saved=sc.frame_current
    # Keep a copy of the complete active action. Only the 23 rotation channels
    # for the physical bones are replaced in the new action, within the requested range.
    if original:new=original.copy()
    else:new=bpy.data.actions.new('空动作')
    if archive:
        if original:
            original.use_fake_user=True
            arm['回退动作']=original.name
        else:arm['回退动作']=''
        arm['回退联动']=not any(c.mute for n in HAIR for c in arm.pose.bones[n].constraints if c.name=='跟随中间发束')
    new.name='菲比啾比 · 物理缓存'
    active_constraints(arm,False)
    anim.action=new
    end=sc.frame_end+int(s.loop)
    curve_map={}
    for i,n in enumerate(DYN):
        pb=arm.pose.bones[n]
        pb.rotation_mode='XYZ'
        path=pb.path_from_id('rotation_euler')
        for k in range(3):
            fc=new.fcurves.find(path,index=k)
            if not fc:fc=new.fcurves.new(path,index=k,action_group=n)
            for j in reversed(range(len(fc.keyframe_points))):
                pt=fc.keyframe_points[j]
                if sc.frame_start<=pt.co[0]<=end:fc.keyframe_points.remove(pt,fast=True)
            fc.update();curve_map[(i,k)]=fc
    for idx,rotations in enumerate(s.motion+([s.motion[0]] if s.loop else [])):
        for i,angles in enumerate(rotations):
            for k in range(3):
                pt=curve_map[i,k].keyframe_points.insert(sc.frame_start+idx,angles[k],options={'FAST'})
                pt.interpolation='LINEAR'
    for fc in curve_map.values():fc.update()
    new['jubi_settings']=json.dumps(s.settings,ensure_ascii=False,sort_keys=True)
    arm['模拟结果']='%d 帧  /  发尾 %.1f mm  /  衣摆 %.1f mm'%(len(s.frames),*s.report['max_shift_mm'])
    sc.frame_set(saved);bpy.context.view_layer.update()
    return s
def restore(sc,arm):
    if '回退动作' not in arm:raise ValueError('当前工程里没有上一次缓存。')
    back=arm['回退动作'];the_action=bpy.data.actions.get(back) if back else None
    if back and not the_action:raise ValueError('备份动作已改名。请在动作编辑器里手动切换。')
    active_constraints(arm,arm.get('回退联动',True))
    arm.animation_data.action=the_action
    for name in DYN:arm.pose.bones[name].rotation_euler=(0,0,0)
    del arm['回退动作']
    if '模拟结果' in arm:del arm['模拟结果']
    sc.frame_set(sc.frame_current);bpy.context.view_layer.update()
class JUBI_OT_simulate(bpy.types.Operator):
    bl_idname='jubi.bake_physics';bl_label='计算并烘焙当前帧范围'
    bl_description='复制当前动作并写入 15 根长发和 8 根衣摆的旋转。修改前的动作保存在工程中'
    bl_options={'REGISTER','UNDO'}
    def execute(self,context):
        sc=context.scene;rig=getrig(sc)
        try:
            sim=bake(sc,rig)
            res=sim.report['residual_mm']
            self.report({'INFO'} if res<1 else {'WARNING'},rig['模拟结果']+('  碰撞余量不足 %.1f mm'%res if res>1 else ''))
            return {'FINISHED'}
        except Exception as ex:
            self.report({'ERROR'},str(ex));return {'CANCELLED'}
class JUBI_OT_undo(bpy.types.Operator):
    bl_idname='jubi.undo_physics';bl_label='切回烘焙前的动作'
    bl_options={'REGISTER','UNDO'}
    def execute(self,context):
        try:restore(context.scene,getrig(context.scene))
        except Exception as ex:
            self.report({'ERROR'},str(ex));return {'CANCELLED'}
        return {'FINISHED'}
class JUBI_OT_debug(bpy.types.Operator):
    bl_idname='jubi.show_physics';bl_label='显示 / 隐藏碰撞体'
    def execute(self,context):
        c=bpy.data.collections.get(PREVIEW)
        if not c:return {'CANCELLED'}
        c.hide_viewport=not c.hide_viewport
        return {'FINISHED'}
class JUBI_PT_panel(bpy.types.Panel):
    bl_label='菲比啾比  /  衣发物理';bl_space_type='VIEW_3D';bl_region_type='UI'
    bl_category='啾比物理'
    @classmethod
    def poll(cls,context):return getrig(context.scene) is not None
    def draw(self,context):
        o=getrig(context.scene);ui=self.layout;ui.use_property_split=False
        box=ui.box();box.label(text='五列长发   /   八片衣摆',icon='PHYSICS')
        for n,*_ in SETTINGS:
            if n in o:box.prop(o,'["'+n+'"]',text=n,slider='回弹' in n or n=='阻尼')
        ui.operator('jubi.show_physics',icon='HIDE_OFF')
        ui.separator()
        row=ui.row(align=True);row.prop(context.scene,'frame_start',text='起');row.prop(context.scene,'frame_end',text='止')
        row=ui.row();row.scale_y=1.45;row.operator('jubi.bake_physics',icon='PLAY')
        if '回退动作' in o:ui.operator('jubi.undo_physics',icon='LOOP_BACK')
        if '模拟结果' in o:ui.label(text=o['模拟结果'])
        ui.label(text='改动动作或参数后，重新烘焙。')
CLASSES=(JUBI_OT_simulate,JUBI_OT_undo,JUBI_OT_debug,JUBI_PT_panel)
def register():
    for cls in reversed(CLASSES):
        old=getattr(bpy.types,cls.__name__,None)
        if old:bpy.utils.unregister_class(old)
    for cls in CLASSES:bpy.utils.register_class(cls)
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':area.spaces.active.show_region_ui=True
if __name__=='__main__':register()

