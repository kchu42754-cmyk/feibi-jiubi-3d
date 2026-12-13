# SPDX-License-Identifier: GPL-3.0-or-later
# Code only. Artwork and other project assets are separately licensed. See LICENSE and NOTICE.md.
# Action loop. Pose targets in rig coordinates, local Euler controls for body sway.
frames=144
sc.render.fps=24;sc.render.fps_base=1.
sc.frame_start=1;sc.frame_end=frames
def bend(name,degrees):
    p=pb[name];basis=p.bone.matrix_local.to_3x3().normalized()
    r=Euler([radians(a) for a in degrees],'XYZ').to_matrix()
    p.rotation_euler=(basis.transposed()@r@basis).to_euler('XYZ',p.rotation_euler)
def offset(name,d):
    p=pb[name]
    p.location=p.bone.matrix_local.to_3x3().inverted()@V(d)
def aim(name,pt):
    offset(name,Vector(pt)-pb[name].bone.head_local*1000.)
def keypose(names,f,rot=True,mov=True):
    for nm in names:
        if rot:pb[nm].keyframe_insert('rotation_euler',frame=f,group=nm)
        if mov:pb[nm].keyframe_insert('location',frame=f,group=nm)
def setting(k,value,f):
    rig[k]=value;rig.keyframe_insert(data_path='["'+k+'"]',frame=f,group='面部与帽饰')
def wave_motion():
    # Each record specifies lateral weight shift, squat, trunk sway, head tilt, head turn,
    # hand poses on screen left and right, and the raised foot.
    rest=(177,-37,226,0)
    low=(179,-59,241,.13)
    near=(158,-148,283,.58)
    belly=(104,-187,302,.72)
    lift=(175,-151,352,.82)
    cheek=(172,-163,408,1.)
    high=(181,-174,426,1.)
    openarm=(250,-110,376,.68)
    side=(224,-98,304,.49)
    hug=(104,-204,350,.88)
    table=[
      (0,0,0,0,0,0,rest,rest,0),
      (6,-2,-12,-2,-1,-4,near,near,0),
      (12,-12,-3,-3,-5,-5,lift,lift,0),
      (18,-24,-6,-4,-7,-6,high,cheek,27),
      (24,-21,-14,-2,-6,-5,cheek,lift,14),
      (30,-4,-12,0,-2,-1,lift,lift,0),
      (36,15,-6,3,5,6,cheek,high,-24),
      (42,24,-4,3,7,7,cheek,high,-29),
      (48,14,-12,3,4,5,lift,cheek,-8),
      (54,0,-14,0,0,0,belly,belly,0),
      (60,-10,-6,-3,-4,-6,openarm,side,5),
      (66,-22,-3,-3,-7,-9,high,side,30),
      (72,-18,-11,-3,-5,-5,lift,near,14),
      (78,0,-14,0,0,0,hug,hug,0),
      (84,10,-5,3,3,5,side,openarm,-8),
      (90,22,-3,3,6,8,side,high,-28),
      (96,14,-10,3,4,6,near,lift,-11),
      (102,0,-13,0,0,0,belly,belly,0),
      (108,-6,-7,-2,-1,-5,near,near,2),
      (114,2,-12,1,1,1,hug,hug,0),
      (120,5,-9,1,3,6,belly,belly,-2),
      (126,-5,-15,0,-3,-4,near,near,0),
      (131,0,-3,0,1,1,openarm,openarm,0),
      (140,0,-6,0,0,0,low,low,0),
      (144,0,0,0,0,0,rest,rest,0)]
    for t,x,z,tilt,head,yaw,left,right,step in table:
        f=t+1
        # Keep contact at both feet. The unweighted foot moves to the beat.
        offset('Hips',(x,0,z))
        bend('Hips',(0,tilt*.35,yaw*.23))
        bend('Spine',(-abs(head)*.05,tilt*.17,yaw*.11))
        bend('Chest',(-abs(head)*.10,tilt*.33,yaw*.20))
        bend('UpperChest',(-abs(head)*.05,tilt*.15,yaw*.14))
        keypose(['Spine','UpperChest'],f,True,False)
        bend('Head',(abs(head)*.58,head,yaw*.63))
        keypose(['Hips','Chest','Head'],f)
        for s,d in sides:
            a=left if s==-1 else right
            h,j,k,u=a
            aim('HandIK'+d,(s*h,j,k))
            pn=pb['Elbow'+d].bone.head_local*1000.
            aim('Elbow'+d,pn.lerp(Vector((s*252,-42,115)),u)+Vector((0,280*u*(1-u),0)))
            raisefoot=max(0,s*step)
            aim('FootIK'+d,(61*s+s*raisefoot*.38,-3-raisefoot*1.54,42+raisefoot))
            bend('FootIK'+d,(-raisefoot*.37,-s*raisefoot*.29,0))
            keypose(['HandIK'+d,'Elbow'+d,'FootIK'+d],f)
            bend('Toes'+d,(-raisefoot*.24,0,0))
            bend('Thumb'+d,(4*u,-6*u*s,4*u*s))
            bend('Fingers'+d,(-8*u,3*s*u,0))
            bend('Shoulder'+d,(0,-3*u*s,0))
            pb['ArmTwist'+d].rotation_euler.y=radians(s*u*4)
            pb['ThighTwist'+d].rotation_euler.y=radians(-s*raisefoot*.15)
            keypose([k+d for k in ['Toes','Thumb','Fingers','Shoulder','ArmTwist','ThighTwist']],f,True,False)
    for t,value in [(0,0),(12,1),(46,0),(59,2),(74,0),(85,1),(96,0),(105,3),(129,0),(144,0)]:
        setting('表情',value,t+1)
    for t,v in [(0,0),(5,0),(7,1),(9,0),(50,0),(52,1),(54,0),(79,0),(81,1),(83,0),(100,0),(102,1),(104,0),(138,0),(140,1),(142,0),(144,0)]:
        setting('眨眼',float(v),t+1)
    for k,keys in {'张嘴':[(0,0),(12,.5),(18,.94),(27,.46),(42,.7),(54,0),(64,.35),(78,.1),(90,.84),(102,0),(126,0),(132,1),(144,0)],
                '视线左右':[(0,0),(12,-.5),(30,.22),(41,.58),(53,0),(70,-.33),(86,.5),(99,0),(114,-.2),(123,.29),(132,0),(144,0)],
                '视线上下':[(0,0),(12,.32),(35,.18),(50,-.5),(68,.2),(94,.25),(110,-.14),(132,.33),(144,0)]}.items():
        for t,v in keys:setting(k,float(v),t+1)
    action=rig.animation_data.action
    action.name='菲比啾比 · 举手小步舞'
    def soften():
        for fc in action.fcurves:
            for pt in fc.keyframe_points:
                if fc.data_path=='["表情"]':pt.interpolation='CONSTANT'
                else:
                    pt.interpolation='BEZIER';pt.handle_left_type='AUTO_CLAMPED';pt.handle_right_type='AUTO_CLAMPED'
            fc.update()
    soften()
    # Drive secondary bones with a damped oscillator. Integrate substeps, with a
    # warm-up cycle, then store the result as editable keyframes.
    def fc(path,i=0):
        ch=action.fcurves.find(path,index=i)
        return np.array([ch.evaluate(f) for f in range(1,frames+1)])
    lean=fc('pose.bones["Head"].rotation_euler',2)*180/pi
    sway=fc('pose.bones["Hips"].location')*1000
    bounce=fc('pose.bones["Hips"].location',1)*1000
    def spring(q,hz,damping):
        w=hz*2*pi;dt=1/24/8
        out=[];x=0.;v=0.
        for t in range(-frames*2,frames+1):
            a,b=q[(t-1)%frames],q[t%frames]
            for i in range(8):
                target=a+(b-a)*(i+1)/8
                v+=dt*(w*w*(target-x)-2*damping*w*v);x+=v*dt
            if t>=0:out.append(x)
        return np.array(out)
    direct=np.r_[lean,lean[0]]
    shift=spring(sway,1.6,.63)-np.r_[sway,sway[0]]
    ht=spring(bounce,2.4,.66)-np.r_[bounce,bounce[0]]
    ca=spring(lean,1.95,.65)-direct
    cb=spring(lean,1.48,.61)-direct
    for t in range(0,frames+1,2):
        a=ca[t];b=cb[t];m=shift[t];z=ht[t]
        for nm,angles in {'Hair.A':(-.07*z,-.78*direct[t]-.35*a-.13*m,0),
                'Hair.B':(-.21*z,-.7*b-.19*m,-.21*b),
                'Hair.Tip':(-.12*z,-.25*b-.11*m,0),
                'Scarf.End':(.32*abs(z),-.23*m,0),
                'Sash.End':(-.12*abs(a),.15*b,-.08*m),
                'Charm.End':(-.1*abs(z),-.12*m,0),
                'Hat':(.18*z,.21*a,.13*a),
                'Hem':(-.2*z,-.19*m,0),'Sash':(-.15*abs(a),.24*b,-.22*m),
                'Scarf':(max(0,-.88*z),-.35*m,.24*b),
                'Charm':(-.17*abs(z),-.18*m,0)}.items():
            bend(nm,angles)
            keypose([nm],t+1,True,False)
        for i in range(8):
            angle=i*tau/8.
            nm='Hem.%02d'%(i+1)
            u=.8*abs(z)+.18*sin(angle)*m
            bend(nm,(-cos(angle)*u,-sin(angle)*u,0))
            keypose([nm],t+1,True,False)
        for s,d in sides:
            for pre,mult in [('Inner',.5),('Outer',1.)]:
                for k in range(1,4):
                    nm='Hair.'+pre+str(k)+d
                    bend(nm,(.05*s*m*mult,-.05*k*m*mult-.15*s*abs(z),.06*mult*b))
                    keypose([nm],t+1,True,False)
            bend('Temple'+d,(.07*z,-.07*m,0))
            keypose(['Temple'+d],t+1,True,False)
    soften()
    for f,n in [(1,'站姿'),(19,'举手'),(43,'换重心'),(67,'闭眼笑'),(91,'星星眼'),(115,'气鼓鼓'),(132,'张开双手')]:
        sc.timeline_markers.new(n,frame=f)
    sc.frame_set(1);update()

