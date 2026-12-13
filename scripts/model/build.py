# SPDX-License-Identifier: GPL-3.0-or-later
# Code only. Artwork and other project assets are separately licensed. See LICENSE and NOTICE.md.
"""菲比啾比 • 3D character from a turnaround. Blender 4.5 LTS. No external assets needed."""
import bpy, bmesh, os, sys, json
from math import *
from mathutils import Vector, Matrix
import numpy as np
from pathlib import Path
DIR=Path(__file__).resolve().parent.parent
ARGS=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
TEST='test' in ARGS
QA=Path(os.environ.get('PHOEBE_CHECKS',str(DIR/'04_预览')))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.unit_settings.system='METRIC'
sc.unit_settings.length_unit='MILLIMETERS'
sc.view_settings.view_transform='Standard'
sc.view_settings.look='None'
def collection(name):
    c=bpy.data.collections.new(name);sc.collection.children.link(c);return c
def empty(name,parent=None):
    e=bpy.data.objects.new(name,None);col.objects.link(e)
    e.empty_display_type='PLAIN_AXES';e.empty_display_size=.022;e.parent=parent
    return e
col=collection('00  •  Phoebe Jubi   |   总控')
root=empty('菲比啾比   /   Phoebe Jubi');root.empty_display_size=.12
grp=root
def group(name):
    global col,grp
    col=collection(name)
    grp=empty(name.split('  •  ')[-1]+'  |  GROUP',root)
ink='361c22';goldink='c6944c'
hair='ffe8ae';white='fffefb';skin='fff0df';coffee='453035'
navy='1e2850';blue='378de5';gold='ffda8b'
def rgb(s):
    if isinstance(s,str):return np.array(list(bytes.fromhex(s)),dtype=float)
    return np.asarray(s,dtype=float)
def mix(a,b,t):
    return rgb(a)+(rgb(b)-rgb(a))*np.clip(t,0.,1.)[...,None]
def smooth(t):
    a=np.clip(t,0,1);return a*a*(3-2*a)
mats={}
def mat(k,base):
    if k in mats:return mats[k]
    m=bpy.data.materials.new(k)
    m.use_nodes=True;m.use_backface_culling=True;m.use_backface_culling_shadow=True
    m.diffuse_color=tuple((rgb(base)/255.)**2.2)+(1.,)
    n=m.node_tree.nodes;n.clear()
    v=n.new('ShaderNodeVertexColor');v.layer_name='Paint';v.location=(-400,0)
    out=n.new('ShaderNodeOutputMaterial');out.location=(100,0)
    m.node_tree.links.new(v.outputs['Color'],out.inputs['Surface'])
    mats[k]=m;return m
def putpaint(me,clr):
    c=me.color_attributes.new(name='Paint',type='BYTE_COLOR',domain='POINT')
    vals=np.ones((len(me.vertices),4),dtype=np.float32);vals[:,:3]=np.clip(clr/255.,0,1)
    c.data.foreach_set('color_srgb',vals.ravel());me.color_attributes.active_color=c
def base_shade(p,n,base,amp):
    shade=(n@np.array([-.44,-.63,.65]))
    s=.22+.55*np.clip(.4-shade,0,1)+.20*smooth((.02-shade)/.23)
    c=rgb(base)
    if base==hair:return mix(c,'db8b4d',s*amp*.34)+np.clip(shade,0,1)[:,None]*[4,8,14]
    if base in [white,'fcfaff']:return mix(c,'9991b5',s*amp*.26)+np.clip(shade,0,1)[:,None]*8
    if base==skin:return mix(c,'ec9b83',s*amp*.24)
    return c*(1+amp*(.11-s[:,None]*.25))+amp*np.clip(shade-.4,0,1)[:,None]*[10,12,21]
def piece(name,v,f,base,ol=0,oc=ink,amp=1,paint=None,style=None,closed=True,flip=False,par=None,stripes=None,grid=None):
    # Design units are mm, the third coordinate follows the reference top to bottom.
    a=np.asarray(v,dtype=float)
    if col.name[:3] in ('01A','01B','01C','01D'):
        # A softer cheek on the exposed side, with the chin very slightly off centre.
        xx,yy,rr=a.T.copy()
        L=np.clip(-xx/228.,0.,1.)
        R=np.clip(xx/228.,0.,1.)
        a[:,0]+=smooth((L-.811)/.235)*(24*np.exp(-((rr-723)/52)**2)-5*np.exp(-((rr-787)/31)**2))
        a[:,0]-=smooth((R-.79)/.23)*10*smooth((rr-676)/91)+14*smooth((rr-785)/66)
        a[:,2]-=(17*R**1.75+3*L*L)*smooth((rr-758)/88)
        a[:,2]+=3.4*smooth((rr-798)/48)*(1-smooth((abs(xx)-26)/125))
        if col.name.startswith('01D'):
            cheek=smooth((abs(xx)-185)/42)*np.exp(-((rr-785)/33)**2)
            a[:,0]+=np.sign(xx)*cheek*8.
            a[:,2]+=3.1*cheek
    if col.name.startswith('07  '):
        # Fit the entire bib and its hardware onto the new sloping chest.
        xx,yy,rr=a.T.copy()
        q=np.clip((rr-843)/277,0,1)
        if name.startswith('蓝绶带'):
            a[:,0]=xx*(.805+.176*q);a[:,1]=yy*.76-12-28*q
        elif name.startswith(('蓝领巾','四芒星','领巾')):
            a[:,0]=xx*.91;a[:,1]=yy*(.76+.17*q);a[:,2]=rr+3
        else:
            a[:,0]=xx*(.685+.285*q)
            a[:,1]=yy*(.71+.28*q)
    if col.name.startswith('02  '):
        # tuck the upper hair volume into the opening under the sloped brim
        th=radians(20.2);co=cos(th);si=sin(th)
        xx,yy,rr=a.T.copy()
        height=(yy-44)*si+(437-rr)*co
        depth=(yy-44)*co-(437-rr)*si
        frac=np.sqrt((xx/242)**2+(depth/223)**2)
        top= -17-22*smooth((frac-.85)/.50)
        corr=np.maximum(height-top,0)*smooth((frac-.60)/.33)
        height-=corr*.96
        a[:,1]=44+depth*co+height*si;a[:,2]=437+depth*si-height*co
        a[:,2]+=np.maximum(0.,376-a[:,2])*.972
        # Turn the roots in under the cap to preserve a continuous outer silhouette.
        blend=smooth((475-a[:,2])/101)*smooth((a[:,1]+200)/169)
        a[:,0]*=1-.19*blend
        a[:,1]*=1-.27*blend
    p=a.copy();p[:,2]=1285-p[:,2];p*=.001
    center=(p.min(axis=0)+p.max(axis=0))*.5;p-=center
    me=bpy.data.meshes.new(name)
    me.from_pydata(p.tolist(),[],f);me.update()
    if closed:
        bm=bmesh.new();bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
        if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
        bm.to_mesh(me);bm.free();me.update()
    elif flip:me.flip_normals();me.update()
    me.polygons.foreach_set('use_smooth',np.ones(len(f),dtype=bool))
    ob=bpy.data.objects.new(name,me);col.objects.link(ob)
    ob.parent=par or grp;ob.location=center if not par else center-par.matrix_world.translation
    normals=np.zeros(len(v)*3,dtype=np.float32)
    me.vertices.foreach_get('normal',normals);nn=normals.reshape(-1,3).astype(float)
    c=base_shade(a,nn,base,amp)
    if paint:c=paint(a,nn,c)
    if base==hair and name.startswith(('摘帽','刘海','长发')):
        xx,yy,rr=a.T
        val=.08+.26*smooth((rr-381)/154)+.15*smooth((yy+100)/343)
        soft=mix('fff1c2','f2c076',val-.1*np.exp(-((rr-424-.0008*xx**2)/84)**2))
        c=mix(c,soft,smooth((638-rr+125*smooth(yy/125))/119))
    if stripes:
        # Share the surface points at each seam, assigning the two sides distinct corner colours.
        # This keeps normals and the outline continuous even when the cuffs bend.
        loopidx=np.empty(len(me.loops),np.int32)
        me.loops.foreach_get('vertex_index',loopidx)
        fsz=np.empty(len(me.polygons),np.int32);me.polygons.foreach_get('loop_total',fsz)
        mid=np.repeat(np.minimum.reduceat(loopidx,np.cumsum(fsz)-fsz),fsz)
        vals=stripes(a,nn,c,loopidx,mid)
        attr=me.color_attributes.new(name='Paint',type='BYTE_COLOR',domain='CORNER')
        rgba=np.ones((len(loopidx),4),dtype=np.float32);rgba[:,:3]=np.clip(vals/255.,0,1)
        attr.data.foreach_set('color_srgb',rgba.ravel());me.color_attributes.active_color=attr
    else:putpaint(me,c)
    me.materials.append(mat(style or ('彩绘 | '+base),base))
    if ol:
        width=ol(a,nn) if callable(ol) else ol
        fac=1.34 if oc==ink else 1.08
        qc=p+nn*np.array(width).reshape(-1,1)*.001*fac
        def diffuse(data,reps,cols=0):
            z=data.copy().reshape(*grid,3)
            for _ in range(reps):
                z[1:-1]=.5*z[1:-1]+.25*(z[:-2]+z[2:])
            for _ in range(cols):
                z=.5*z+.25*(np.roll(z,1,1)+np.roll(z,-1,1))
            return z.reshape(-1,3)
        if grid and name.startswith(('短袜','圆肩','连指','蓝绶带','皮质垂饰','肩绳','斜挎带','蓝领巾','举手 | 袖','巧克力色','飞翘发束','外套','领边金线')):
            # Smooth sharp changes in the *offset* alone so that outlines follow the original contour.
            delta=diffuse(qc-p,12,2)
            qc=p+delta
            if name.startswith(('圆肩','连指','短袜','举手 | 袖')):
                qc=diffuse(qc,6)
            if name.startswith('短袜'):
                qc[:,2]=p[:,2]-.0097*smooth((a[:,2]-1234)/38)
                midx=61*np.sign(a[:,0])
                expand=smooth((a[:,2]-1234)/21)
                qc[:,0]=p[:,0]+(.0097-.0014*expand)*(a[:,0]-midx)/49
                qc[:,1]=p[:,1]+.009*(a[:,1]+12*smooth((a[:,2]-1232)/33))/58
                qc[:,1]+=.002*expand*smooth((a[:,1]+5)/34)
            if name.startswith(('斜挎带','肩绳')):
                qc=diffuse(qc,3)
            if name.startswith('蓝领巾 • 燕尾'):
                qc[:,2]-=.0039*smooth((a[:,2]-986)/20)
                qc=diffuse(qc,3,10)
                qc[:,2]+=.003*smooth((np.abs(a[:,0]+27)-26)/7.5)*smooth((a[:,2]-994)/23)
                zz=qc.reshape(*grid,3)
                zz[-1,:,:]=.8*zz[-2,:,:]+.20*zz[-1,:,:]
        if grid and '脸颊' in name:
            fade=smooth((a[:,2]-748)/60)[:,None]
            qc+=fade*(diffuse(qc,8,4)-qc)
        if name.startswith('长发 • 披肩'):
            qc=p+diffuse(qc-p,12,9)
            t=smooth((a[:,2]-1035)/40)[:,None]
            qc[:,:2]+=(p[:,:2]-qc[:,:2])*t*(1-smooth((abs(a[:,0])-220)/108)[:,None])
            qc[:,2]+=(p[:,2]-.011-qc[:,2])*t[:,0]*smooth((a[:,2]-1050)/32)
            qc=diffuse(qc,5,2)
            low=smooth((a[:,2]-1045)/31)
            qc[:,2]+=low*(.0015*np.cos(a[:,0]/60)+.1852-qc[:,2]-center[2])*.35
        if name.startswith('刘海 • 锯齿'):
            # Open silhouette shell. Exclude the reverse of the inner surface from the outline.
            q=np.ones(len(p))
            xx,yy,rr=a.T
            radial=np.stack((xx,yy-7),axis=1)
            taper=smooth((635-rr)/74)*smooth((rr-385)/43)
            qc=p.copy()
            qc[:,:2]+=(.013*taper[:,None]-.0013)*radial/np.maximum(1.,np.linalg.norm(radial,axis=1,keepdims=True))
        if name.startswith('外套 • 连摆'):
            # End the silhouette at the rolled edge. Never project the outline through the lining.
            ext=8.7*(1.-smooth((np.arange(len(a))//grid[1]-34)/4))
            ext*=1.-1.05*smooth((-a[:,1]-58)/37)*smooth((a[:,2]-988)/54)
            radial=a[:,:2]-[0,1]
            qc=p.copy()
            qc[:,:2]+=.001*ext[:,None]*radial/np.maximum(1.,np.linalg.norm(radial,axis=1,keepdims=True))
        out=bpy.data.meshes.new(name+' • 轮廓')
        if name.startswith('刘海 • 锯齿'):
            rev=[tuple(reversed(t.vertices)) for t in me.polygons if len(t.vertices)==4 and 1<=min(t.vertices)%grid[1]<36 and np.min(a[list(t.vertices),2])<625]
        elif name.startswith('外套 • 连摆'):
            rev=[tuple(reversed(t.vertices)) for t in me.polygons if len(t.vertices)==4 and min(t.vertices)<robe_outline_end]
            qc=qc[:max(max(q) for q in rev)+1]
        else:rev=[tuple(reversed(t.vertices)) for t in me.polygons]
        out.from_pydata(qc.tolist(),[],rev);out.update()
        line=bpy.data.objects.new(name+'  /  轮廓线',out);col.objects.link(line);line.parent=ob
        out.materials.append(mat('墨线 | '+oc,oc))
        putpaint(out,mix(oc,ink,q) if name.startswith('刘海 • 锯齿') else rgb(oc));line.hide_select=True
    return ob
def hermite(table,steps=5,loop=False):
    p=np.array(table,dtype=float);res=[]
    for i in range(len(p)-int(not loop)):
        b=p[i];c=p[(i+1)%len(p)]
        a=p[i-1] if i>0 or loop else 2*b-c
        d=p[(i+2)%len(p)] if i+2<len(p) or loop else 2*c-b
        for j in range(steps):
            t=j/steps
            res.append(b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*b-a-3*c+d))))
    if not loop:res.append(p[-1])
    return np.array(res)
def interp(q,tbl):
    a=np.array(tbl)
    return float(np.interp(q,a[:,0],a[:,1]))
def sgnpow(x,n):
    return copysign(abs(x)**n,x)
def bridge(nt,ns,loop=False,caps=True):
    f=[]
    for i in range(nt if loop else nt-1):
        for j in range(ns):
            k=i*ns;l=(i+1)%nt*ns;h=(j+1)%ns
            f.append((k+j,k+h,l+h,l+j))
    if not loop and caps:f.extend([tuple(range(ns-1,-1,-1)),tuple(range((nt-1)*ns,nt*ns))])
    return f
def rings(name,arr,base,ol=0,loop=False,**kw):
    ns=len(arr[0]);nt=len(arr)
    ff=bridge(nt,ns,loop)
    if name in ('长发 • 披肩波浪','蓝领巾 • 燕尾'):
        # Close shaped hems from front to back without a wide concave ngon.
        ff.pop()
        for j in range(-ns//4,ns//4):
            nodes=[j,j+1,ns//2-j-1,ns//2-j]
            ff.append(tuple(dict.fromkeys((nt-1)*ns+u%ns for u in nodes)))
    return piece(name,[p for r in arr for p in r],ff,base,ol,grid=(nt,ns),**kw)
def loft(name,prof,base,ol=0,seg=56,steps=4,exp=1,alter=None,**kw):
    rr=[]
    for r,w,d,x,y in hermite(prof,steps):
        row=[]
        for j in range(seg):
            t=tau*j/seg
            p=(x+w*sgnpow(sin(t),exp),y-d*sgnpow(cos(t),exp),r)
            row.append(alter(*p,t) if alter else p)
        rr.append(row)
    return rings(name,rr,base,ol,**kw)
def ball(name,x,y,r,w,d,h,base,ol=0,seg=40,lat=20,**kw):
    prof=[(r+h*sin(t),w*cos(t),d*cos(t),x,y) for t in np.linspace(-pi/2+.012,pi/2-.012,lat+1)]
    return loft(name,prof,base,ol,seg=seg,steps=1,**kw)
def stroke(name,path,base,ol=0,steps=5,seg=12,loop=False,flat=1,**kw):
    pts=hermite(path,steps,loop);arr=[]
    old=None
    for i,p in enumerate(pts):
        u=(pts[(i+1)%len(pts)] if i+1<len(pts) or loop else p) - (pts[i-1] if i or loop else p)
        axis=Vector(u[:3]).normalized()
        v=Vector((0,1,0)) if old is None else old
        if abs(v.dot(axis))>.985:v=Vector((0,0,1)) if abs(axis.z)<.985 else Vector((1,0,0))
        v=(v-axis*v.dot(axis)).normalized();old=v
        w=axis.cross(v).normalized()
        arr.append([p[:3]+np.array(v*(flat*cos(tau*j/seg))+w*sin(tau*j/seg))*max(.1,p[3]) for j in range(seg)])
    return rings(name,arr,base,ol,loop=loop,**kw)
def ribbon(name,section,base,ol=0,steps=4,seg=32,ex=.55,**kw):
    # cross section [x,y,row, horizontal half-width, depth, slant, yaw]
    rr=[]
    for x,y,r,w,d,sl,yaw in hermite(section,steps):
        a=[]
        for j in range(seg):
            t=tau*j/seg
            dx=sgnpow(sin(t),ex)*max(.4,w)
            dy=-sgnpow(cos(t),ex)*max(.4,d)
            a.append((x+dx*cos(yaw)-dy*sin(yaw),y+dy*cos(yaw)+dx*sin(yaw),r+sl*dx))
        rr.append(a)
    return rings(name,rr,base,ol,**kw)
def symmetric(name,s):
    return name+('.L' if s>0 else '.R')
def disk(name,fn,base,paint=None,seg=56,nr=10,flip=False,**kw):
    v=[fn(0,0)]
    for i in range(1,nr+1):
        for j in range(seg):
            a=tau*j/seg
            v.append(fn(i/nr*cos(a),i/nr*sin(a)))
    f=[(0,1+(j+1)%seg,1+j) for j in range(seg)]
    f.extend(tuple(k+1 for k in q) for q in bridge(nr,seg,caps=False))
    # x-right, r-down: flipped orientation towards viewer

    return piece(name,v,f,base,amp=0,paint=paint,closed=False,flip=flip,**kw)


# 01 • Face. Curved eye inlays follow the cheek instead of a flat plane.
group('01  •  面部与表情')
headprof=[(380,30,30,0,2),(414,147,142,0,0),(480,224,207,0,-4),(555,257,233,0,-7),(625,257,234,0,-8),(698,249,228,0,-12),(739,239,223,0,-14),(763,234,223,0,-21),(785,227,219,0,-25),(806,211,205,0,-25),(826,170,162,0,-23),(837,117,126,0,-19),(844,66,74,0,-16),(847,9,12,0,-16)]
ht=hermite(headprof,7)
def fy(x,r):
    w,d,cy=(np.interp(r,ht[:,0],ht[:,k]) for k in (1,2,4))
    return cy-d*max(.00001,1-abs(x/w)**1.81)**(1/1.81)
def facepaint(p,n,c):
    x,y,r=p.T
    rad=((abs(x)-149)/65)**2+((r-793)/44)**2
    c=mix(c,'ffa299',(.31*np.exp(-.83*rad)+.37*smooth((1.22-rad)*2.2))*smooth((-y+5)/85))
    c=mix(c,'ffbe95',smooth((683-r)/92)*.58)
    c=mix(c,'ffdabf',smooth((abs(x)-160)/56)*smooth((-y+35)/72)*.19)
    if mode==3:
        # Continuous warm blush across the nose, fading towards the hair and chin.
        flush=np.exp(-((r-743)/118)**2)*smooth((-y+17)/110)
        c=mix(c,'f46b57',.84*flush)
        c=mix(c,'ea594e',.20*np.exp(-((r-750)/51)**2-(x/97)**2)*smooth(-y/120))
    return c
ball('颈部',0,0,850,49,49,45,skin,3.5)
for s in (-1,1):
    ball(symmetric('耳朵 • 小圆耳',s),s*177,15,724,23,44,46,skin,1.5)

# Each expression is an isolated collection, with its own face geometry and paint.
faces=[]
facenames=['微笑','星星眼','闭眼笑','气鼓鼓']
def expression(i):
    for k,cc in enumerate(faces):
        cc.hide_render=cc.hide_viewport=k!=i
def softline(name,path,radius,base):
    pts=np.array(path)
    u=pts[1]-pts[0];u=u/np.linalg.norm(u)
    v=pts[-1]-pts[-2];v=v/np.linalg.norm(v)
    roundpts=[(*(pts[0]-u*radius*.96),radius*.23),(*(pts[0]-u*radius*.72),radius*.73)]
    roundpts+=[(*q,radius) for q in pts]
    roundpts+=[(*(pts[-1]+v*radius*.72),radius*.73),(*(pts[-1]+v*radius*.96),radius*.23)]
    return stroke(name,roundpts,base,steps=4,seg=16,amp=.22)
for mode in range(4):
    group('01'+chr(65+mode)+'  •  表情  '+facenames[mode])
    faces.append(col)
    def named(x):return facenames[mode]+' | '+x
    loft(named('脸颊'),headprof,skin,9.8,seg=176,steps=7,exp=2/1.81,paint=facepaint,style='肤色 | 杏桃')
    for s in (-1,1):
        def label(nm):return named(symmetric(nm,s))
        cx=s*116-5;cr=725-s*2.4
        if mode==3:cx=s*124-4;cr=728-s*1.6
        def eyept(u,v,extra=0):
            u1=u*(1-.024*v)
            x=cx+71*u1+v*s*4
            r=cr+74*v-u*s*1.8
            if mode==3:
                # Keep a round lower contour. Only the upper lid overlaps the eye.
                x=cx+71.5*u*(1-.012*v)+1.6*s*v
                r=cr+76*v-2.2*s*u-10*s*u*max(0,-v)**2
                lid=663.5-.209*(abs(x+3)-123)
                r=.5*(r+lid+hypot(r-lid,2.6))
            return (x,fy(x,r)-2.7-5.5*(1-u*u-v*v)-extra,r)
        if mode!=2:
            # Every high-contrast edge is a contour on the eye, separate from the soft iris gradients.
            def iris_layer(nm,uv,depth,base,shade=None,se=112,nr=14):
                coords=[]
                def pos(u,v):
                    a,b=uv(u,v);coords.append((a,b))
                    return eyept(a,b,depth)
                def colour(p,n,c):
                    return shade(*np.array(coords).T) if shade else c
                disk(label(nm),pos,base,colour,seg=se,nr=nr)
            if mode!=3:iris_layer('眼白',lambda u,v:(u*1.036,v*1.052),-1.12,'fff7ef')
            def rimcolour(u,v):
                rad=np.hypot(u,v)
                c=mix('271321','594679',smooth((v+.27)/.71))
                c=mix(c,'a08ad9',np.exp(-((rad-.913)/.054)**2)*.52*smooth((v+.16)/.68))
                if mode==3:c=mix(c,'51304e',.30*smooth((v+.27)/.78))
                return mix(c,'281627',smooth((rad-.96)/.04)*.4)
            iris_layer('瞳缘',lambda u,v:(u,v),0,'3b2140',rimcolour,128,30)
            def inside(u,v):
                k=.828+.039*v
                return u*k,v*k
            def dusk(u,v):
                c=mix('29132f','865b94',smooth((v+.76)/1.1))
                if mode==3:return mix('251829','624664',smooth((v+.85)/.98))
                return mix(c,'a471aa',np.exp(-((v+.04)/.26)**2)*.31)
            iris_layer('紫瞳 • 上弦',inside,.74,'694675',dusk)
            def lilac(u,v):
                c=mix('c7a8e6','8271b7',smooth((v+.02)/.94))
                c=mix(c,'debfff',np.exp(-((v-.49)**2/.19+u*u/.26))*.46)
                if mode==3:return mix('9c89c7','7467a6',smooth((v+.05)/.89))
                return mix(c,'f5deff',np.exp(-((v-.178*u*u+.035)/.04)**2)*.27)
            v0=.104
            def arc(u,v):
                t=(1+v/max(.0001,sqrt(max(0.,1-u*u))))*.5
                x=u*sqrt(1-v0*v0)
                return inside(x,(-.048+.152*u*u)*(1-t)+sqrt(max(.0,1-x*x))*t)
            iris_layer('紫瞳 • 下弦',arc,1.43,'ad90df',lilac,144,24)
            iris_layer('瞳心',lambda u,v:((-.008 if mode==3 else -.075)*s+.53*u+.02*s*v,-.59+.312*v if mode==3 else -.497+.337*v),1.6,'301426',
                       lambda u,v:mix('271321','38142d',smooth((v+.61)/.51)),104,14)
            iris_layer('反光 • 薰衣草',lambda u,v:(-.014*s+.224*u,.628+.139*v) if mode==3 else (-.066*s+.259*u,.638+.151*v),2.02,'e0c9fa',
                       lambda u,v:mix('b59bda','9382bc',smooth((v-.47)/.32)) if mode==3 else mix('f4e1ff','d5c1f5',smooth((v-.48)/.30)),76,9)
            if mode==1:
                def sparkle(u,v):
                    k=1/(1+.93*abs(sin(2*atan2(v,u)))**.86)
                    return eyept(-s*.042+u*k*.612,-.32+v*k*.619,2.9)
                disk(label('星光'),sparkle,'fffef2',seg=104,nr=20)
                disk(label('星尘'),lambda u,v:eyept(.48*s+.062*u,.21+.064*v,2.7),'fff9e4',seg=28,nr=5)
            elif mode==3:
                disk(label('高光'),lambda u,v:eyept(.005*s+.399*u,-.667+.147*v-.067*s*u,2.94),'fff9ed',seg=80,nr=12)
            else:
                disk(label('高光'),lambda u,v:eyept(-s*.078+(.395 if s==1 else .328)*u,-.513+.177*v+.054*u*s,2.94),'fffdf7',seg=64,nr=8)
            path=[]
            if mode==3:
                pts=[(58,676),(87,670),(123,663),(159,655),(188,648),(204,644)]
            else:pts=[(75,642),(97,635),(123,634),(148,638),(174,649),(196,664),(205,675)]
            for x,r in pts:
                x=x*s-3
                deep=min(fy(x,r)-11,-278*sqrt(1-(x/296)**2)-3+16*smooth((r-649)/35))
                if mode==3:
                    near=fy(x,r)-15.2
                    deep=near+(deep-near)*smooth((abs(x)-94)/58)
                path.append((x,deep,r))
            softline(label('眉弓'),path,12.4 if mode!=3 else 11.75,ink)
        else:
            for j,d in enumerate([-1,1]):
                softline(label('弯眼 '+str(j)),[(x*s,fy(x,r)-6,r) for x,r in [(77,717),(110,717+d*15),(143,717+d*30),(168,717+d*42)]],14.7,ink)
    if mode==3:
        # One set of diagonal strokes across the bridge of the nose.
        for i in range(5):
            x=-39+17.5*i;r=749+.57*(i-2)**2-.52*i
            h=16-.8*(i-2)**2
            softline(named('红晕 '+str(i)),[(x+t*8.5,fy(x+t*8.5,r-t*h)-2.4,r-t*h) for t in [-1.,0.,1.]],2.05,'d15045')
    def smile(u,v):
        w,h=[(16,9),(23,16),(38,28),(22,3.2)][mode]
        x=u*w-(5 if mode==3 else 10);r=[786,781,780,792][mode]+v*h-1.3*u
        r+=(6.1*u*u if mode==3 else -4.8*u*u+2.7*max(0,-v)**3)
        if mode in [1,2]:
            r-=h*.26*u*u;r+=h*.22*max(-v,0)**3
        return (x,fy(x,r)-2.6-1.7*(1-u*u-v*v),r)
    if mode==3:disk(named('小嘴'),smile,'a84442',seg=72,nr=12)
    else:disk(named('小嘴'),smile,'9e4850' if mode!=2 else 'a63546',lambda p,n,c:mix(c,'fa8d80',smooth((p[:,2]-(776 if mode!=2 else 783))/16)*.87),seg=64,nr=15)
expression(0)

# 02 • Long hair, wraparound section with soft waves
group('02  •  长发与刘海')
haircoll=col
def mane(p,n,c):
    x,y,r=p.T
    c=mix(c,'e8aa5b',.21*smooth((.12-n[:,1])/.78)*smooth((r-731)/142))
    c=mix(c,'b97830',.14*smooth((627-r)/130))
    c=mix(c,'fff4cb',.17*np.exp(-((r-650-.0012*x*x)/136)**2))
    return mix(c,'ffe9ad',.25*smooth((r-981)/88))
# The opening behind each ear recedes at the neck. The skirt of hair turns out again at the tips.
sections=[(328,114,154,-30,16,0),(383,216,227,-64,33,0),(460,277,277,-96,38,0),(550,311,303,-94,68,0),(629,321,315,-67,73,0),(668,318,310,-21,79,0),(698,315,307,24,87,0),(727,313,303,48,100,0),(752,312,299,51,103,0),(777,311,296,39,103,0),(801,310,295,14,104,0),(827,310,295,17,106,0),(872,318,302,38,107,0),(954,349,324,62,120,.17),(1012,361,332,80,130,.43),(1055,354,323,94,141,.78),(1075,343,316,112,154,.94),(1085,328,304,125,167,1),(1090,312,291,135,177,1),(1092,289,263,146,186,1)]
arr=[]
for r,w,b,a,inside,g in hermite(sections,5):
    half=[(0,b),(.27*w,b-.027*(b-a)),(.58*w,b-.104*(b-a)),(.837*w,b-.245*(b-a)),(.95*w,b-.431*(b-a)),(w,a+.32*(b-a)),(.975*w,a+.10*(b-a)),(.88*w,a),(.78*w,a+.058*(b-a)),(.65*w,inside+.07*(b-inside)),(.47*w,inside+.06*(b-inside)),(.24*w,inside+.024*(b-inside)),(0,inside)]
    # The inside of each tip rounds into the common lower surface.
    # Keep successive sections nested to avoid folds in the silhouette.
    blend=smooth((r-1020)/69)
    for j,ygoal in [(6,178),(7,177),(8,177),(9,182),(10,184),(11,186)]:
        x,y=half[j]
        half[j]=(x,y+(ygoal+inside-186-y)*blend)
    section=half+[(-x,y) for x,y in half[-2:0:-1]]
    def hemshape(x,y):
        u=abs(x)
        notch=7*exp(-((u-202)/60)**2)
        end=4*cos(x/61)+1.0*sin(x/40)-notch+2.3*(x/290)**4-4
        return (x+g*5,y+g*2*sin(x/75),r+g*end)
    rimpts=hermite(section,8,True)
    # Adaptive sampling puts the extremal point of both sides on the cap boundary.
    sample=np.interp(np.arange(192),[0,48,96,144,192],[0,40,96,152,192])
    tab=np.vstack((rimpts,rimpts[:1]))
    xy=np.stack([np.interp(sample,np.arange(193),tab[:,k]) for k in range(2)],axis=1)
    arr.append([hemshape(x,y) for x,y in xy])
rings('长发 • 披肩波浪',arr,hair,lambda p,n:(8.9-3.0*smooth((p[:,2]-1080)/15))*(1-.99*smooth((120-p[:,1])/108)*smooth((720-p[:,2])/62)),paint=mane)
# Shaped bangs with one painted edge, no strokes crossing either eye.
tips=[(-116,615),(-91,641),(-78,664),(-66,703),(-60,698),(-57,691),(-54,708),(-48,739),(-45.8,746),(-43,704),(-39,658),(-35,645),(-30,639),(-27,627),(-24,638),(-18,637),(-9,637),(-6,624),(-3,636),(10,637),(17,631),(22,635),(26,638),(30,623),(33,637),(38,647),(41,666),(43,713),(45,766),(47,776),(51,768),(51.7,779),(52,812),(53.5,830),(56.5,831),(65,810),(73,781),(80,739),(87,683),(93,660),(108,634),(116,622)]
tipdata=hermite(tips,10)
def edge(angle):
    return np.interp(angle,tipdata[:,0],tipdata[:,1])
def fringe(angle,r,thick=0):
    t=radians(angle+copysign(3.7,angle)*smooth((abs(angle)-32)/13)*smooth((r-630)/94)*(1-smooth((r-754)/82)))
    sx=interp(r,[(310,144),(365,192),(416,236),(485,271),(550,291),(610,299),(698,293),(777,278),(843,252)])
    sy=interp(r,[(310,129),(365,178),(416,215),(485,249),(550,268),(610,279),(700,270),(788,251),(843,226)])
    x=(sx+thick)*sin(t);y=7-(sy+thick)*cos(t)
    if r>670:
        q=smooth((r-670)/167)
        y+=q*21
        x-=q*(20 if x>0 else 12)*copysign(1,x)
    return (x,y,r)
def bangpaint(p,n,c):
    x,y,r=p.T
    c=mix(c,'d48d4d',smooth((498+.00145*x*x-r)/115)*.20)
    c=mix(c,'fff1be',.24*np.exp(-((r-531-.00089*x*x)/62)**2))
    return c
pts=[]
angles=np.linspace(-116,116,465)
for a in angles:
    btm=edge(a);top=318+.0029*a*a
    path=[(top,-31),(top,-10)]
    path+=[(top+(btm-top-18)*t,2+3*sin(pi*t)) for t in np.linspace(.02,1,34)]
    path.extend([(btm-10,1),(btm-5,0),(btm-1,-4),(btm,-10),(btm-3,-18),(btm-13,-27)])
    path.extend([(top+(btm-top-20)*t,-33) for t in np.linspace(1,.09,12)])
    pts.append([fringe(a,z,h) for z,h in path])
rings('刘海 • 锯齿发梢与侧鬓',pts,hair,lambda p,n:1.25*smooth((-p[:,1]-80)/61)*smooth((p[:,2]-405)/47)*(1-smooth((p[:,2]-593)/38)),oc=goldink,paint=bangpaint)
curve=[(*fringe(a,edge(a)-1,-2.5),6.7*smooth((90-abs(a))/18)+.55) for a in np.linspace(-90,90,388)]
stroke('刘海 • 发梢描金',curve,goldink,steps=1,seg=22,amp=.16)
for j,coords in enumerate([
    [(-55,596,.3),(-55.5,601,4),(-56,638,5.2),(-57,668,5.5),(-57,690,4.5)],
    [(-31,541,.8),(-32,547,5),(-36,587,5.8),(-39,631,5.7),(-41,673,4.3)],
    [(-11,526,.8),(-12,530,4.8),(-15,567,5.6),(-17,615,5.4),(-18,638,5.4)],
    [(10,519,1),(11,525,4.8),(13.5,562,5.3),(15.5,604,5),(16,632,4.8)],
    [(38,521,1),(39,538,5.2),(41,597,5.5),(42,648,5),(43,710,4.6),(45,766,3.3)],
    [(77,621,.7),(77,629,4.4),(76,682,5.4),(73,734,5.2),(70,788,4.2)]]):
    a,r,d=coords[1]
    coords[0]=(a,r-4.,.3)
    coords.insert(1,(a,r-2.8,d*.68))
    stroke('刘海 • 发束线 %02d'%(j+1),[(*fringe(a,r,4.9),d) for a,r,d in coords],goldink,amp=.16,flat=.94,steps=7,seg=20)

# Complete rounded hair underneath the removable hat
group('02B  •  摘帽发顶')
dome=col
def gloss(p,n,c):
    x,y,r=p.T
    c=mix(c,'fff1c9',.25*np.exp(-((r-391-.00075*x*x)/58)**2))
    return c
loft('摘帽 • 圆弧发顶',[(326,6,5,-9,19),(328,42,44,-9,19),(339,94,98,-8,18),(362,154,166,-5,16),(397,218,226,-3,16),(445,266,263,-1,19),(506,294,287,0,22),(563,311,302,0,17),(630,314,295,0,17),(674,296,266,0,20),(695,258,238,0,24),(715,205,203,0,29)],hair,lambda p,n:7.1*smooth((652-p[:,2])/108),seg=144,steps=6,paint=gloss,alter=lambda x,y,r,t:(x,y+smooth((r-451)/129)*smooth((cos(t)+.03)/.41)*70-5*smooth((r-545)/96)*smooth((.01-cos(t))/.62),r))
dome.hide_render=dome.hide_viewport=True
group('03A  •  帽边发束')
tuftcoll=col
# Flipped strand on her right temple
ribbon('飞翘发束',[(-258,-84,437,9,10,.03,0),(-283,-105,446,32,25,-.04,-.22),(-302,-115,489,36,27,-.07,-.42),(-323,-108,539,20,17,-.4,-.35),(-349,-94,564,2,2,0,0)],hair,6.6,ex=.95,seg=48,steps=7)
ribbon('发束 • 内影',[(-255,-131,450,3,3,0,0),(-272,-147,472,18,9,0,0),(-287,-148,502,12,10,0,0),(-296,-137,523,2,2,0,0)],'54303a',0,ex=.99,steps=7)


group('03  •  发饰')
def pin(t,lift):
    x=165+t[0];r=495+t[1]
    angle=degrees(asin(x/interp(r,[(415,232),(485,268),(550,290),(610,298)])))
    return (x,fringe(angle,r,9)[1]-lift-6*smooth((514-r)/55),r)
def pinbar(name,ax,az,w,h,z,base,ol):
    if ol:
        pinbar(name+' • 底边',ax,az,w+8,h+8,z-4.6,ink,0)
    # rounded bar bends with head
    n=hypot(ax,az);ax/=n;az/=n
    a=[]
    rad=min(h*.84,7.5 if not ol and base!=ink else 9.2)
    section=[]
    for a0 in np.linspace(0,pi*.5,9):
        section.append((-w+rad-rad*cos(a0),h-rad+rad*sin(a0)))
    section+=[(d,h) for d in np.linspace(-w+rad,w-rad,14)[1:-1]]
    section+=[(-d,b) for d,b in section[8::-1]]
    for delta,sw in section:
        row=[]
        lift=.32+.68*(1-max(0,(abs(delta)-w+rad)/rad)**2)**.5
        for t in np.arange(32)*tau/32:
            k=sw*sgnpow(sin(t),.58)
            u=delta*ax-k*az;v=delta*az+k*ax
            row.append(pin((u,v),z+sgnpow(cos(t),.6)*lift*6))
        a.append(row)
    def enamel_light(p,n,c):
        x,y,r=p.T
        dx=(x-165)*ax+(r-495)*az
        dy=-(x-165)*az+(r-495)*ax
        glow=np.exp(-((dy+5.5)/1.9)**2-((dx+9.)/22.)**2)
        return mix(c,'a4e9ff',.64*glow)
    rings(name,a,base,0,amp=.9 if base!=ink else .05,paint=enamel_light if base!=ink else None)
pinbar('发夹 • 纵',.50,.866,45,10,16,'1564b9',8.4)
pinbar('发夹 • 横',.866,-.50,33,10,31,'2684de',8)
group('04  •  斜檐帽与星纹')
hatcoll=col
def hat_on(enabled):
    dome.hide_viewport=dome.hide_render=enabled
    for k in (tuftcoll,hatcoll):k.hide_viewport=k.hide_render=not enabled
def hat(t,rx,ry,h,dr=0):
    tilt=radians(20.2)
    x=rx*sin(t);v=-ry*cos(t)
    return (x,44+v*cos(tilt)+h*sin(tilt),437+v*sin(tilt)-h*cos(tilt)+dr)
def rim(t,a,b,h):
    return hat(t,a,b,h,((a-215)/195)*(40*sin(t)**4+10*sin(t)-7*cos(t))+5*sin(t*3))
def hatpaint(p,n,c):
    x,y,r=p.T
    c=mix(c,'cebbd8',smooth((-n[:,2]-.10)/.85)*.10)
    return c
profile=[(171,164,-19),(178,166,4),(243,221,11),(269,246,13),(300,274,14),(337,307,12),(374,337,7),(396,354,2),(407,362,-4),(410,364,-11),(407,362,-18),(397,354,-21),(367,328,-19),(327,291,-17),(296,265,-15),(250,226,-16),(216,205,-22),(177,169,-23)]
rimprof=hermite(profile,3,True)
rings('帽檐 • 月弧',[ [rim(t,a,b,h) for a,b,h in rimprof] for t in np.arange(192)*tau/192],white,8.9,loop=True,paint=hatpaint)
def rimseam(t):
    dr=3+13*sin(t)**4+3*sin(3*t)
    return (*hat(t,281,250,-25,dr),9.2)
stroke('帽檐 • 内沿墨线',[rimseam(t) for t in np.arange(96)*tau/96],ink,steps=2,loop=True,amp=0,seg=24)
def innerband(t):
    dr=3+13*sin(t)**4+3*sin(3*t)
    return [hat(t,w,d,h,dr) for w,d,h in [(281,250,-25),(282,251,-20),(270,236,-16),(145,134,-10),(150,138,-27),(227,205,-33),(258,232,-33)]]
rings('帽檐 • 里衬',[innerband(t) for t in np.arange(192)*tau/192],ink,loop=True,amp=0)
def crown(t,h,k=0):
    q=sqrt(max(.00001,1-(max(0,h)/204)**2))
    return hat(t,q*242+k,q*223+k,h)
rings('帽冠 • 软白呢',[[crown(t,h) for t in np.arange(96)*tau/96] for h in [-9,0,16,30,55,80,100,120,140,155,170,182,191,197,201,203,203.96]],white,7)

# Repeating diamond inlay with a softly scalloped border.
def bandrow(t):
    # Scallops and four-point stars share the same phase around the entire crown.
    a=abs(sin(t*9+.32))
    point=(1-a)**1.65
    hi=100+16*point+14*cos(t)
    mid=59+18*cos(t)
    lo=6+4*cos(t)
    upper=mid+2.5+14*point
    lower=mid-2.5-14*point
    section=[(lo,2),(lo,8),(lo+4,10),(lo+12,10),(lo+16,10),(lo+20,10),
             (lower-6,10),(lower,10),(mid,10.3),(upper,10),(upper+5,10),
             (hi-17,10),(hi-13,10),(hi-2,10),(hi,7),(hi,1),(hi-4,-5),(lo+5,-5)]
    return [crown(t,h,k) for h,k in section]
def trimpaint(p,n,c,idx,first):
    palette=[(ink,ink),(ink,ink),(ink,ink),('4565bb','809aed'),('1e1d40','1d1a3d'),
             ('1a1734','272458'),('272458','302b65'),('5557b4','7f90ef'),('7f90ef','616dd3'),
             ('302956','28254e'),('28254e','1f1734'),('1f1734','20132b'),
             (ink,ink),(ink,ink),(ink,ink),(ink,ink),(ink,ink),(ink,ink)]
    cols=np.array([[rgb(a),rgb(b)] for a,b in palette])
    k=first%18
    return cols[k,((idx%18)==(k+1)%18).astype(int)]
rings('帽带 • 十八连星', [bandrow(t) for t in (np.arange(504)*pi/252-.32/9)],navy,0,loop=True,stripes=trimpaint,style='帽带 | 蓝色波纹')


# Coral blossom set on the band, visible when looking down at the character.
def enamel(u,v,depth=0):
    t=-.56+.0042*u
    return crown(t,55-v,11+depth)
def pin_disk(t):return disk('帽带星徽 • '+t[0],lambda x,y:enamel(t[1]*x,t[2]*y,t[3]),t[4],seg=64,nr=12)
pin_disk(('底边',41,36,2,ink))
pin_disk(('蓝珐琅',32,27,4,'21447e'))
def compass(x,y,b):
    k=1/(1+1.42*abs(sin(2*atan2(y,x)))**1.12)
    return enamel(x*k*b*.91,y*k*b,7+(32-b)*.3)
disk('帽带星徽 • 墨线',lambda x,y:compass(x,y,32),ink,seg=88,nr=12)
disk('帽带星徽 • 珊瑚红',lambda x,y:compass(x,y,22),'de5344',seg=88,nr=12)
# 05 • Tunic with a shaped hem, glove cuffs and striped stockings
group('05  •  白袍与袖口')
def robe_heights(t):
    # A short vent at the front edge only. It does not extend through the lining.
    k=(t+.20+pi)%tau-pi
    return 44*exp(-(k/.119)**2), 20*sin(t)**2
def cloth(p,n,c):
    x,y,r=p.T
    c=mix(c,'bcadca',.21*smooth((964-r)/100))
    return mix(c,'e9daea',.23*smooth((x-54)/66))
# Rounded frustum. Each cross-section is circular in character space with a
# slightly compressed front depth and a continuous outward ease at the hem.
def coat_radius(row):
    t=np.clip((row-841)/282,0.,1.)
    return 56+59*t+36*t**2,53+56*t+19*t**2
def make_robe():
    # One closed mesh. Trace the outside downward, turn the rim, then sweep the lining
    # inward until the small, flat centre. Adjacent materials share all seam vertices.
    global robe_outline_end
    seg=284
    spec=[]
    def station(z,w,d,notch,curve,colour):
        spec.append((z,w,d,notch,curve,colour))
    for z in np.linspace(841,1118,36):
        station(z,*coat_radius(z),smooth((z-991)/120),smooth((z-989)/127),None)
    edge_row=len(spec)-1
    for z,w,d in [(1120,153,130),(1122.7,156,133),(1125.2,156.85,133.85),
                  (1128.6,155.9,132.9),(1130.7,153.5,130.5),(1131.4,150.7,127.7),
                  (1130.9,147,124),(1129.6,144.4,121.4),(1127.3,143,120)]:
        station(z,w,d,1,1,ink)
    robe_outline_end=seg*(edge_row+3)
    # The turned seam forms a narrow light border. The band under the opening
    # bridges the vent without introducing a second intersecting shell.
    turn=len(spec)-1
    for z,w,d,k,g,tint in [
        (1125.5,141.7,118.7,1,1,'eeeaf4'),(1123.7,139.6,116.6,1,1,'e6e1ef'),
        (1122.2,136.7,113.7,1,1,'d7d1e5'),(1120,133.3,110.3,1,.99,'c3bdd8'),
        (1118.3,131,108,1,.98,'b1a9c7')]:
        station(z,w,d,k,g,tint)
    lining=len(spec)-1
    for row in [
        (1117,129.0,106.1,.98,.96,'303358'),(1116.1,127.8,104.7,.83,.94,'33375f'),
        (1115.3,126,103.0,.52,.90,'393e69'),(1114,124,101,.17,.85,'383e68'),
        (1112.3,121.5,98.5,.013,.79,'353a62'),(1109,118,95,0,.69,'30365d'),
        (1105,114,91.5,0,.61,'2d3357'),(1100,109,87,0,.51,'2b3053'),
        (1096,103,82,0,.41,'292e50'),(1092,94,75,0,.32,'272b49'),
        (1088,81,65,0,.20,'242743'),(1085,64,50,0,.08,'22253e'),
        (1083,45,36,0,.0,'20233c'),(1082,27,21,0,.0,'20233c'),
        (1082,11,9,0,.0,'20233c')]:
        station(*row)
    pts=[]
    for z,w,d,cut,side,tint in spec:
        row=[]
        for j in range(seg):
            t=tau*j/seg
            notch,curve=robe_heights(t)
            row.append((w*sin(t),1-d*cos(t),z-cut*notch-side*curve))
        pts.append(row)
    def colours(p,n,c,idx,first):
        rows=idx//seg
        f=first//seg
        vals=cloth(p,n,c)[idx]
        vals[(f>=edge_row)&(f<turn)]=rgb(ink)
        palette=np.array([rgb(q[-1] or white) for q in spec])
        inner=palette[rows].copy()
        inner[rows==turn]=rgb('f2eff8')
        inner[(rows==lining)&(f>=lining)]=rgb('242340')
        vals[f>=turn]=inner[f>=turn]
        return vals
    rings('外套 • 连摆与藏青里衬',pts,white,6.5,stripes=colours,style='白袍 | 折边与内衬')
make_robe()
# The sleeves use a single continuous surface with rounded cuffs and two embedded bindings.
for s in (-1,1):
    label=lambda k:symmetric(k,s)
    R=[(48,0,850,13,20,.23),(69,-2,871,24,30,.52),(96,-9,902,30,35,.68),(122,-17,938,31,37,.61),(145,-24,978,32,39,.51),(162,-31,1019,35,41,.38),(174,-36,1050,37,42,.32),(176,-37,1057,36,42,.31),(177,-37,1062,34,40,.31),(177,-38,1064,32,38,.31)]
    ss=hermite(R,9)
    def sleevepaint(p,n,c,idx,first):
        h=ss[first//48,2]
        colr=cloth(p,n,c)[idx]
        colr[(h>=909)&(h<920)|(h>=1019)&(h<1029)|(h>=1052)]=rgb(ink)
        return colr
    ribbon(label('圆肩 • 反折袖'),[(s*x,y,r,w,d,-s*k,0) for x,y,r,w,d,k in ss],white,lambda p,n:6.85-3.9*smooth((p[:,2]-1054)/20),ex=.97,seg=48,steps=1,stripes=sleevepaint,style='袖口 | 巧克力双线')
    # Piping on the inside edge of each armhole, laid on the flared coat.
    seam=[]
    for r,rad in [(925,1.3),(932,4.1),(939,5.1),(954,5.35),(966,5.1),(976,2.9),(986,.15)]:
        w,d=coat_radius(r)
        seam.append((s*(77+.479*(r-928)),1-d*.37,r,rad))
    stroke(label('圆肩 • 嵌线'),seam,ink,amp=.02,seg=18)
group('06  •  手套与鞋袜')
for s in (-1,1):
    label=lambda nm:symmetric(nm,s)
    glove=[(175,-38,1048,27,34),(180,-41,1068,32,36),(185,-43,1086,31,36),(186,-44,1100,25,31),(187,-44,1108,16,23),(187,-44,1111,3,4)]
    def mitt(p,n,c):
        x,y,r=p.T
        return mix(c,'7c5350',.15*np.exp(-((r-1092)/19)**2-((y+43)/25)**2))
    ribbon(label('连指手套'),[(s*x,y,z,w,d,-s*.29,0) for x,y,z,w,d in glove],coffee,6.1,ex=.9,steps=5,seg=48,paint=mitt)
    ball(label('拇指'),s*163,-68,1085,13,15,17,coffee,2.7,seg=24,lat=14)
    # The skin, sock and dark piping have one silhouette. The toe blends into the foot.
    prof=[(1055,36,37,63,0),(1071,42,43,64,0),(1094,46,48,66,0),(1123,54,53,65,0),(1147,55,55,64,0),(1162,54,55,64,0),(1166,55,56,64,0),(1177,55,56,64,0),(1183,54,55,64,0),(1194,53,54,64,0),(1206,52,54,63,0),(1221,51,53,63,-1),(1234,49,54,63,-3),(1243,49.4,63,63,-9),(1256,51.4,72,63,-12),(1267,49.6,70,63,-13),(1273,40,60,63,-15),(1275,26,46,63,-15)]
    def toe(x,y,r,t):
        shape=6.4*max(0,cos(t))**2
        r-=shape*exp(-((r-1243)/18.5)**2)
        # Rounded heel: the dark outsole comes around the sides of the sock.
        foot=smooth((r-1238)/14)*(1-smooth((r-1267)/8))
        x+=s*0.25*foot+4.4*(1-.52*cos(t))*sin(t)*foot
        return (x,y-7*max(0,cos(t))**3*smooth((r-1220)/35),r-3.4*(cos(t)**2-.5)*smooth((r-1134)/24)*(1-smooth((r-1202)/25)))
    def bootpaint(p,n,c,idx,first):
        x,y,r=p.T
        h=hermite(prof,5)[first//72,0]
        leg=mix(base_shade(p,n,skin,1),'cf835b',.32*smooth((1144-r)/21))
        shoe=base_shade(p,n,'413036',.72)
        shoe=mix(shoe,'875964',.22*np.exp(-((x-60*s+13)/23)**2-((y+74)/14)**2))
        colr=c[idx]
        colr[h<1162]=leg[idx[h<1162]]
        colr[(h>=1162)&(h<1177)|(h>=1193)&(h<1207)]=rgb(ink)
        colr[h>=1243]=shoe[idx[h>=1243]]
        return colr
    loft(label('短袜与圆头鞋'),[(r,.91*w,.96*d,s*(x-2),y) for r,w,d,x,y in prof],white,7.,exp=.87,seg=72,steps=5,alter=toe,stripes=bootpaint,style='长袜 | 清漆皮鞋')

group('07  •  领巾与星徽')
# Dark collar, seated under the chin
loft('高领 • 颈边',[(839,93,83,0,-38),(851,105,86,0,-35),(858,97,80,0,-33)],ink,4,exp=.85)
# Triangular bib, blue sash on her right and cord on her left.
ribbon('巧克力色领片',[(0,-65,855,95,20,0,0),(0,-76,861,94,23,0,0),(0,-87,893,77,24,0,0),(0,-87,936,54,22,0,0),(0,-94,959,39,17,0,0),(0,-97,983,4,9,0,0)],'433033',6)
for s in (-1,1):
    stroke(symmetric('领边金线',s),[(s*90,-95,858,1.8),(s*78,-107,883,2.3),(s*62,-109,917,2.6),(s*57,-109,938,2.4),(s*40,-110,958,.8)],'ffe4b9',1.8)
for j in range(2):
    stroke('肩绳 • %02d'%(j+1),[(8,-137,911+17*j,5.5),(24,-132,936+17*j,8.5),(54,-118,952+17*j,8.2),(82,-101,947+17*j,8.2),(100,-71,928+17*j,3.8)],'2b3d75' if j==0 else '1f274f',3.2,steps=8,seg=24)
# Harness runs across the coat and holds a hanging tab
stroke('斜挎带',[(24,-108,967,6),(48,-112,989,5.3),(80,-106,1006,5.1),(111,-84,1019,5.7),(122,-40,1018,4.7),(122,4,1010,3)],'a77547',3.6,seg=24,steps=8)
ribbon('皮质垂饰',[(76,-105,997,2,3,0,.38),(78,-108,1002,7,5,0,.38),(81,-110,1019,10,7,.03,.39),(84,-118,1067,10,7,.04,.39),(88,-125,1110,14,8,.03,.34),(89,-125,1126,11,6,0,.3),(89,-125,1132,3,3,0,.3)],'63453b',4.5,ex=.69,steps=8,seg=48)
for x,y,r,sz in [(47,-124,989,9),(109,-104,1019,12)]:
    ball('黄铜搭扣',x,y,r,sz,sz*.75,sz+1,gold,4.1,seg=36,lat=20)
    ball('黄铜搭扣 • 光斑',x-2,y-sz*.74,r-2,sz*.52,2,sz*.51,'fff4cd',seg=20,lat=12)
stroke('皮饰 • 镶金扣',[(80,-131,1105,2.2),(80,-132,1093,2.3),(82,-132,1083,2.15),(87,-132,1081,2.2),(92,-131,1085,2.2),(94,-131,1105,2.2)],gold,seg=18)
ball('皮饰 • 铆钉',87,-133,1102,3.3,3,3.4,'f8d489',seg=20,lat=10)
ribbon('蓝绶带 • 肩侧',[(-74,-88,848,17,10,0,-.48),(-115,-82,869,29,12,-.45,-.56),(-159,-76,911,25,14,-.82,-.62),(-181,-79,945,15,12,-.59,-.56),(-190,-83,981,12,10,-.52,-.49),(-209,-79,1010,3,3,-.22,-.48)],blue,5.5,ex=.79,steps=8,seg=44)
def scarf(x,y,r,t):
    return (x,y,r-22*exp(-(abs(x+30)/21)**2)*smooth((r-942)/76))
def silkpaint(p,n,c):
    x,y,r=p.T
    line=smooth((abs(x+29)-23)/8)
    c=mix(c,'2370c5',.25*line)
    c=mix(c,'8bdfff',.36*np.exp(-((x+55)/3.0)**2-((r-934)/64.)**2))
    return mix(c,'336cba',.37*smooth((911-r)/50))
loft('蓝领巾 • 燕尾',[(852,28,11,-20,-117),(866,33,13,-24,-130),(893,34,14,-30,-144),(942,37,16,-33,-151),(994,38,15,-32,-154),(1027,37,12,-29,-159),(1030,36,12,-29,-159)],blue,6.05,seg=116,steps=7,exp=.66,alter=scarf,paint=silkpaint)
for i in range(2):
    softline('蓝领巾 • 飞羽 '+str(i+1),[(-39,-171,954+15*i),(-31,-171,960+15*i),(-22,-171,953+15*i)],3.1,'abd9fc')
def star(x,y,r,w,h):
    a=[(x,y-6,r),(x,y+6,r)]
    for i in range(8):
        t=i*pi/4;k=.28 if i%2 else 1
        a.append((x+w*k*sin(t),y,r-h*k*cos(t)))
    f=[q for i in range(8) for q in ((0,i+2,(i+1)%8+2),(1,(i+1)%8+2,i+2))]
    piece('四芒星 • 镜面',a,f,'ffe28d',1.65)
ball('四芒星 • 底座',2,-164,891,23,13,23,'311614',0,seg=64,lat=28)
ball('四芒星 • 托圈',2,-172.25,891,14,5.55,20,'311614',0,seg=36,lat=18)
star(2,-178,891,18,26)
exec((DIR/'05_制作脚本'/'studio.py').read_text(encoding='utf-8-sig'))

