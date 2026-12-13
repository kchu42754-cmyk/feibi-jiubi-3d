# SPDX-License-Identifier: GPL-3.0-or-later
# Code only. Artwork and other project assets are separately licensed. See LICENSE and NOTICE.md.
"""Extra joints for retargeting, secondary motion and local detail."""
def reparent(name,parent):
    b=bones[name];b.use_connect=False;b.parent=bones[parent]
bone('Center',(0,0,195),(0,0,240),'Root',False)
bone('Groove',(0,0,216),(0,0,251),'Center',False)
reparent('Hips','Groove')
bone('Spine',(0,0,254),(0,0,313),'Hips')
reparent('Chest','Spine')
bones['Hips'].tail=V((0,0,254))
bone('UpperChest',(0,0,374),(0,0,419),'Chest')
reparent('Neck','UpperChest')
bones['Chest'].tail=V((0,0,374))
reparent('Scarf','UpperChest')
bone('Eyes',(0,-291,560),(0,-349,560),'Head',False)
bone('Fringe',(0,-232,724),(0,-271,639),'Head')
def split(n,child,t):
    b=bones[n]
    mid=b.head.lerp(b.tail,t)
    bone(child,mid*1000.,b.tail*1000.,n)
    b.tail=mid
split('Scarf','Scarf.End',.54)
split('Sash','Sash.End',.54)
split('Charm','Charm.End',.55)
for s,d in sides:
    bone('Shoulder'+d,(20*s,0,407),(55*s,0,421),'UpperChest')
    reparent('Arm'+d,'Shoulder'+d)
    for n in ['HandIK','Elbow']:reparent(n+d,'UpperChest')
    for n in ['Arm','Forearm','Thigh','Shin']:
        b=bones[n+d]
        nt=bone(n+'Twist'+d,b.head.lerp(b.tail,.43)*1000.,b.tail*1000.,b.name)
        nt.roll=b.roll
    bone('Thumb'+d,(171*s,-55,211),(159*s,-79,190),'Hand'+d)
    bone('Fingers'+d,(183*s,-43,201),(185*s,-44,173),'Hand'+d)
    bone('Toes'+d,(61*s,-34,29),(61*s,-86,25),'Foot'+d)
    bone('Eye'+d,(s*9,-6,560),(s*9,-212,560),'Eyes')
    bone('Temple'+d,(235*s,-128,655),(224*s,-161,496),'Head')
# Independent local adjustments on the two master back-hair joints.
split('Hair.B','Hair.Tip',.56)
for s,d in sides:
    for j,x in [('Inner',151),('Outer',285)]:
        off=100 if j=='Outer' else 0
        parent='Head'
        for i,(a,b) in enumerate([((x,170-off,570),(x,181-off,376)),((x,181-off,376),(x,200-off,285)),((x,200-off,285),(x,215-off,213))]):
            n='Hair.'+j+str(i+1)+d
            bone(n,(a[0]*s,*a[1:]),(b[0]*s,*b[1:]),parent,True,i>0)
            parent=n
for k in range(8):
    a=k*tau/8.
    bone('Hem.%02d'%(k+1),(108*sin(a),-95*cos(a),248),(148*sin(a),-122*cos(a),159),'Hem')

