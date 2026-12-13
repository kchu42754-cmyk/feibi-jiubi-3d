# SPDX-License-Identifier: GPL-3.0-or-later
# Code only. Artwork and other project assets are separately licensed. See LICENSE and NOTICE.md.
"""Spatial skinning in rest coordinates, shared with the inverted outline shells."""
def span(x,knots):
    w=[]
    a=np.ones_like(x)
    for lo,hi in zip(knots,knots[1:]):
        b=fade(x,lo,hi)
        w.append(a-b);a=b
    return w+[a]
def weights(o,v):
    x,y,z=v.T
    name=o.name.split('  /')[0]
    key=kind(o)
    d='.L' if '.L' in name else '.R'
    if key=='01' and name.startswith('颈部'):
        t=fade(z,408,453);return {'Neck':1-t,'Head':t}
    if key=='04':return 'Hat'
    if name.startswith('长发'):
        a,b,c,e=span(z,[551,426,327,235])
        w={'Head':a}
        for strip,(typ,sd) in zip(span(x,[-286,-146,0,146,286]),[('Outer','.R'),('Inner','.R'),('',''),('Inner','.L'),('Outer','.L')]):
            for i,q in enumerate([b,c,e]):
                n='Hair.'+typ+str(i+1)+sd if typ else ['Hair.A','Hair.B','Hair.Tip'][i]
                w[n]=q*strip
        return w
    if name.startswith('刘海'):
        side=fade(abs(x),158,214)
        v1=fade(z,689,479)*side
        v2=fade(z,724,630)*(1-side)
        return {'Head':1-v1-v2,'Fringe':v2,'Temple.L':v1*(x>0),'Temple.R':v1*(x<=0)}
    if key in ('01A','01B','01D') and ('.L' in name or '.R' in name) and '眉弓' not in name:return 'Eye'+d
    if key.startswith(('01','02','03')):return 'Head'
    if name.startswith('圆肩'):
        if '反折' in name:h=np.repeat(z.reshape(-1,48).mean(1),48)
        else:h=z-9.
        bend=fade(h,399,290)
        wrist=fade(h,248,207)*.63
        shoulder=fade(h,387,439)*.62
        a=fade(h,414,343)*.82
        b=fade(h,333,225)*.90
        return {'Shoulder'+d:shoulder*(1-bend),'Arm'+d:(1-shoulder)*(1-bend)*(1-a),
                'ArmTwist'+d:(1-shoulder)*(1-bend)*a,'Forearm'+d:bend*(1-wrist)*(1-b),
                'ForearmTwist'+d:bend*(1-wrist)*b,'Hand'+d:wrist*bend}
    if key=='06':
        if name.startswith('短袜'):
            h=np.repeat(z.reshape(-1,72).mean(1),72)
            bend=fade(h,171,84)
            ankle=fade(h,74,38)
            a=fade(h,199,124)*.76;b=fade(h,128,48)*.85
            toe=fade(y,-26,-68)
            return {'Thigh'+d:(1-bend)*(1-a),'ThighTwist'+d:(1-bend)*a,
                'Shin'+d:bend*(1-ankle)*(1-b),'ShinTwist'+d:bend*(1-ankle)*b,
                'Foot'+d:bend*ankle*(1-toe),'Toes'+d:bend*ankle*toe}
        if name.startswith('拇指'):
            t=fade(z,216,189)
            return {'Hand'+d:1-t,'Thumb'+d:t}
        h=np.repeat(z.reshape(-1,48).mean(1),48)
        t=fade(h,246,207);curl=fade(h,209,180)
        return {'Forearm'+d:(1-t)*.1,'ForearmTwist'+d:(1-t)*.9,'Hand'+d:t*(1-curl),'Fingers'+d:t*curl}
    if name.startswith('蓝绶带'):
        t=fade(z,377,321)
        return {'Sash':1-t,'Sash.End':t}
    if name.startswith('蓝领巾'):
        a,b,c=span(z,[398,345,281])
        return {'UpperChest':a,'Scarf':b,'Scarf.End':c}
    if name.startswith(('皮质','皮饰')):
        a,b,c=span(z,[285,244,189])
        return {'Hips':a,'Charm':b,'Charm.End':c}
    if name.startswith(('领边','高领','肩绳','四芒星','巧克力','外套','黄铜','斜挎')):
        a,b,c,e=span(z,[236,284,339,401])
        h=fade(z,267,165) if name.startswith('外套') else 0.*z
        w={k:q*(1-h) for k,q in zip(['Hips','Spine','Chest','UpperChest'],(a,b,c,e))}
        if name.startswith('外套'):
            u=(np.arctan2(x,-y)*8/tau)%8
            sector=fade(z,239,178)
            w['Hem']=h*(1-sector)
            for k in range(8):w['Hem.%02d'%(k+1)]=h*sector*fade(abs((u-k+4)%8-4),1.,0.)
        return w
    raise RuntimeError('No weights: '+o.name)

