import re, numpy as np
from PIL import Image, ImageDraw
SRC=open('gridiron-16.html').read()
RAMP=[0,52,87,116,144,172,206,255]
h2r=lambda h:[int(h[i:i+2],16) for i in (1,3,5)]
r2h=lambda c:'#%02X%02X%02X'%tuple(int(round(v)) for v in c)
def hsv(r,g,b):
    r,g,b=r/255,g/255,b/255
    mx,mn=max(r,g,b),min(r,g,b); d=mx-mn; h=0
    if d:
        if mx==r: h=((g-b)/d+6)%6
        elif mx==g: h=(b-r)/d+2
        else: h=(r-g)/d+4
        h*=60
    return h,(d/mx if mx else 0),mx
LEGAL=[(r2h([R,G,B]),)+hsv(R,G,B) for R in RAMP for G in RAMP for B in RAMP]
_mc={}
def match(hx):
    k=hx.upper()
    if k in _mc: return _mc[k]
    r,g,b=h2r(k); mx=max(r,g,b)
    if mx<40: _mc[k]=('#000000',False); return _mc[k]
    lift=mx<52
    if lift: f=52/mx; r,g,b=r*f,g*f,b*f
    th,ts,tv=hsv(r,g,b); best=None;bc=1e9
    for hexv,h,s,v in LEGAL:
        dh=abs(h-th); dh=360-dh if dh>180 else dh
        c=4.0*(v-tv)**2+1.6*(s-ts)**2+2.5*(dh/180)**2*min(s,ts)
        if c<bc: bc,best=c,hexv
    _mc[k]=(best,lift); return _mc[k]
snap=lambda h:match(h)[0]
shade=lambda h,f:snap(r2h([max(0,min(255,v*f)) for v in h2r(h)]))
def kitRamp(c,lo,hi):
    mid=snap(c)
    if mid=='#000000': return ['#000000','#343434','#575757']
    if mid=='#FFFFFF': return ['#747474','#CECECE','#FFFFFF']
    dark=mid
    for f in (lo,lo-.12,lo-.24,.25):
        s=shade(c,f)
        if s!=mid: dark=s;break
    if dark==mid: dark='#000000'
    light=mid
    for f in (hi,hi+.18,hi+.4,2.4):
        s=shade(c,f)
        if s!=mid: light=s;break
    if light==mid: light='#FFFFFF'
    return [dark,mid,light]
def block(name):
    m=re.search(name+r'\s*=\s*\[(.*?)\];',SRC,re.S); return re.findall(r'"([^"]*)"',m.group(1))
BODY,LEG_A,LEG_B=block('const BODY'),block('const LEG_A'),block('const LEG_B')
IDX={'.':0,'X':1,'b':1,'H':2,'h':3,'j':4,'K':5,'N':6,'L':7,'P':8,'Q':9,'W':10,'s':11,'S':12,'r':13,'R':14,'B':15,'D':16}
DIG={'0':['0110','1001','1001','1001','0110'],'1':['0010','0110','0010','0010','0111'],
     '2':['1110','0001','0110','1000','1111'],'3':['1110','0001','0110','0001','1110'],
     '4':['1001','1001','1111','0001','0001'],'5':['1111','1000','1110','0001','1110'],
     '6':['0110','1000','1110','1001','0110'],'7':['1111','0001','0010','0100','0100'],
     '8':['0110','1001','0110','1001','0110'],'9':['0110','1001','0111','0001','0110']}
SKIN=[['#340000','#573434'],['#573434','#905734'],['#905734','#AC7457'],['#AC7457','#CE9074'],['#CE9074','#FFAC90']]
POSITIONS=[('QB',1,19),('RB',20,49),('WR',80,89),('WR',10,19),('TE',80,89),('OT',70,79),('OG',60,69),
           ('C',50,59),('DE',90,99),('DT',90,99),('LB',40,59),('CB',20,39),('S',20,39),('K',1,9)]
dist=lambda a,b:sum(abs(x-y) for x,y in zip(h2r(a),h2r(b)))
def pal(hel,jer,pan,tri,skin=1):
    H,J,P=kitRamp(hel,.58,1.42),kitRamp(jer,.58,1.42),kitRamp(pan,.74,1.24)
    p=['#FF00FF']*17; p[1]='#000000'
    p[2],p[3],p[4]=H; p[5],p[6],p[7]=J; p[8],p[9],p[10]=P
    p[11],p[12]=SKIN[skin]
    p[13]=shade(tri,.6); p[14]='#343434' if snap(tri)=='#000000' else snap(tri)
    p[15]='#575757'
    cands=[p[10],p[14],'#FFFFFF','#000000']
    p[16]=next((c for c in cands if dist(c,p[6])>240), max(cands,key=lambda c:dist(c,p[6])))
    return p
def stamp(rows,num):
    g=[list(r) for r in rows]; s=str(num); cols=[8,12] if len(s)==2 else [10]
    for i,ch in enumerate(s):
        gl=DIG[ch]; cx=cols[i]
        for r in range(5):
            for c in range(4):
                if gl[r][c]=='1': g[12+r][cx+c]='D'
    return [''.join(r) for r in g]
def render(kit,num,frame=0,bg=(16,20,30),skin=1):
    P=pal(*kit,skin); rows=stamp(BODY,num)
    s_=LEG_A if frame in (0,2) else LEG_B
    legs=[r[::-1] for r in s_] if frame>=2 else s_
    bob=1 if frame in (1,3) else 0
    img=np.zeros((34,24,3),dtype=np.uint8); img[:]=bg
    def put(g,off):
        for r,row in enumerate(g):
            for c,ch in enumerate(row):
                i=IDX[ch]
                if i: img[off+r,c]=h2r(P[i])
    put(rows,bob); put(legs,23); return img
def seednum(s,salt=0):
    h=2166136261
    for ch in (s+'|'+str(salt)): h=((h^ord(ch))*16777619)&0xFFFFFFFF
    return (h%99)+1
TEAMS=re.findall(r"\('([^']+)','([^']+)','([A-Z0-9]+)',(?:'[^']*',)?'(#[0-9A-Fa-f]{6})','(#[0-9A-Fa-f]{6})','(#[0-9A-Fa-f]{6})','(#[0-9A-Fa-f]{6})'\)",SRC)
