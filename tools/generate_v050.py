#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Original composition coordinates and resulting artwork: CC0-1.0.
# No reference screenshots are loaded or traced. The motifs are independent vector drawings.
import json, math, random, re, zipfile, html, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt
BASE=Path(__file__).resolve().parents[1]
DIST=BASE/'dist'
TAU=math.tau
W,H=480,560
# Navy, blue, turquoise, ivory, gold, orange, ruby, violet, leaf, forest, skin, hair, earth, white.
DAY=['#385C83','#70A6CD','#ABD9DB','#FAE8BA','#E8C469','#DB8955','#A94861','#856DA2','#91B66F','#467D67','#E9B995','#664639','#B48A65','#FFF8E8']
NIGHT=['#273B64','#456B9C','#78A9C4','#FFE9B1','#E8C86E','#D98062','#A73B52','#7875AA','#779D79','#315C58','#DDAE89','#65463E','#A68066','#F7EEDA']
ROSE=['#53658E','#8DB1CB','#C0DACE','#F7E9C9','#DBB666','#E29A80','#BB5274','#9174B0','#A0B97B','#4C886E','#EAC1A1','#725047','#B99478','#FFF5EE']
EARTH=['#446581','#82ACBD','#B8D8C7','#F5E5BB','#D6B566','#D9905F','#A95650','#927AA0','#9EAF67','#52745A','#E1AE86','#68493B','#BF946C','#FFF4DA']
def ellipse(x,y,rx,ry,n=32): return [(x+rx*math.cos(TAU*i/n),y+ry*math.sin(TAU*i/n)) for i in range(n)]
def quad(x,y,w,h):return [(x,y),(x+w,y),(x+w,y+h),(x,y+h)]
def transform(pts,x,y,s=1,rot=0,mirror=False):
 a=math.radians(rot);c=math.cos(a);d=math.sin(a)
 return [(x+s*((-u if mirror else u)*c-v*d),y+s*((-u if mirror else u)*d+v*c)) for u,v in pts]
def bez(pts,n=16):
 out=[pts[0]]
 for i in range(1,len(pts),3):
  a=out[-1];b,c,d=pts[i:i+3]
  for j in range(1,n+1):
   t=j/n;z=1-t;out.append((z**3*a[0]+3*z*z*t*b[0]+3*z*t*t*c[0]+t**3*d[0],z**3*a[1]+3*z*z*t*b[1]+3*z*t*t*c[1]+t**3*d[1]))
 return out
def path(pts,closed=True): return 'M'+' L'.join(f'{x:.1f} {y:.1f}' for x,y in pts)+(' Z' if closed else '')
class Art:
 def __init__(self,seed,palette):
  self.r=random.Random(seed);self.palette=palette;self.shapes=[];self.details=[]
 def p(self,pts,c):self.shapes.append(([(max(0,min(W,x)),max(0,min(H,y))) for x,y in pts],c))
 def e(self,x,y,rx,ry,c):self.p(ellipse(x,y,rx,ry),c)
 def rect(self,x,y,w,h,c):self.p(quad(x,y,w,h),c)
 def t(self,pts,c,x,y,s=1,rot=0,mirror=False):self.p(transform(pts,x,y,s,rot,mirror),c)
 def line(self,pts,width=2.1,stroke='#493f3e'):
  self.details.append(dict(d=path(pts,False),fill='none',stroke=stroke,width=width,pts=pts,z=len(self.shapes)))
 def ink(self,pts,fill='#493f3e'): self.details.append(dict(d=path(pts),fill=fill,stroke=fill,width=.6,pts=pts,z=len(self.shapes)))
 def star(self,x,y,r,c=4,n=4,rot=0):self.p([(x+(r if k%2==0 else r*.32)*math.cos(TAU*k/(2*n)+rot),y+(r if k%2==0 else r*.32)*math.sin(TAU*k/(2*n)+rot)) for k in range(2*n)],c)
 def jewel(self,x,y,r,c):self.p([(x,y-r),(x+r*.66,y),(x,y+r),(x-r*.66,y)],c)
 def leaf(self,x,y,s,rot,c):
  self.t(bez([(0,-24),(18,-9),(20,10),(0,24),(-20,10),(-18,-9),(0,-24)]),c,x,y,s,rot)
  a=transform([(0,-17),(0,17)],x,y,s,rot);self.line(a,1.3)
 def flower(self,x,y,r,petals=6,c=6,centre=4,phase=0):
  for k in range(petals):
   a=TAU*k/petals+phase
   pts=bez([(0,0),(-r*.7,-r*.36),(-r*.5,-r*1.12),(0,-r),(r*.5,-r*1.12),(r*.7,-r*.36),(0,0)],12)
   self.t(pts,c if k%3 else (5 if c==6 else c),x,y,1,math.degrees(a))
  self.e(x,y,r*.28,r*.28,centre)
 def branch(self,x,y,rot,s=1,c=8):
  for j in range(1,5):
   for side in [-1,1]:
    px,py=transform([(side*16,-j*19)],x,y,s,rot)[0];self.leaf(px,py,.56*s,rot+side*56,c if j%2 else 9)
  self.line(transform([(0,5),(0,-88)],x,y,s,rot),2.1)
 def border(self,mode='jewel'):
  # Narrow intentional ornamental frame, divided into large fillable cells.
  for y in range(0,560,40):
   self.rect(0,y,22,40,0 if y//40%2 else 7);self.rect(458,y,22,40,0 if y//40%2 else 7)
  for x in range(22,458,44):
   w=min(44,458-x);self.rect(x,0,w,22,4 if x//44%2 else 6);self.rect(x,538,w,22,4 if x//44%2 else 6)
  for x,y in [(11,11),(469,11),(11,549),(469,549)]:self.jewel(x,y,9,4)
 def sky(self,style='day',horizon=350):
  # irregular joined stained-glass panes, muted coordinated neighbouring colours
  xs=[0,72,151,236,321,402,480]
  ys=[0,78,160,247,horizon]
  points=[[(x if i in (0,len(xs)-1) else x+self.r.randint(-13,13),y if j in (0,len(ys)-1) else y+self.r.randint(-14,14)) for i,x in enumerate(xs)] for j,y in enumerate(ys)]
  for j in range(len(ys)-1):
   for i in range(len(xs)-1):
    colors=([0,1,1,2] if style=='night' else [1,2,2,3] if style=='day' else [2,3,7,1])
    self.p([points[j][i],points[j][i+1],points[j+1][i+1],points[j+1][i]],colors[(i+j*2+self.r.randint(0,1))%len(colors)])
 def land(self,river=False):
  for j in range(4):
   y=336+j*56
   xx=[0,78,156,240,324,402,480]
   top=[(x,y+13*math.sin(x/72+j*1.6)) for x in xx];bottom=[(x,560 if j==3 else y+56+13*math.sin(x/72+(j+1)*1.6)) for x in xx]
   for i in range(6):self.p([top[i],top[i+1],bottom[i+1],bottom[i]],(8,9,12,8)[(i+j)%4])
  if river:
   pts=[(295,350),(345,350),(278,396),(300,435),(425,474),(440,560),(270,560),(322,497),(234,445),(207,407)]
   self.p(pts,1);self.p([(314,352),(334,352),(258,400),(280,438),(393,480),(409,560),(352,560),(365,500),(252,448),(229,406)],2)
   for y,x in [(401,238),(439,263),(481,371),(526,373)]:self.line([(x-13,y),(x+10,y-3)],2)
 def sun(self,x,y,r=48):
  for k in range(12):
   a=TAU*k/12;self.p([(x+(r+8)*math.cos(a-.10),y+(r+8)*math.sin(a-.10)),(x+(r+37)*math.cos(a),y+(r+37)*math.sin(a)),(x+(r+8)*math.cos(a+.10),y+(r+8)*math.sin(a+.10))],5 if k%2 else 4)
  self.e(x,y,r,r,4)
 def arch(self,x,y,w,h,colors=(0,7,3)):
  # Stone voussoirs around a tall pointed window.
  rx=w/2; ry=h*.32
  for k in range(12):
   a=math.pi+k*math.pi/12;b=a+math.pi/12
   self.p([(x+rx*math.cos(a),y+ry*math.sin(a)),(x+rx*math.cos(b),y+ry*math.sin(b)),(x+(rx-25)*math.cos(b),y+(ry-25)*math.sin(b)),(x+(rx-25)*math.cos(a),y+(ry-25)*math.sin(a))],colors[k%len(colors)])
  for j in range(5):
   self.rect(x-rx,y+j*(h-ry)/5,25,(h-ry)/5,colors[j%len(colors)])
   self.rect(x+rx-25,y+j*(h-ry)/5,25,(h-ry)/5,colors[(j+1)%len(colors)])
 def cross(self,x,y,s=1,ornate=False):
  # segmented timber or jewel cross: different geometry from the screenshots.
  for j in range(6): self.t(quad(-20,-135+j*45,40,45),12 if j%2 else 4,x,y,s)
  for i in range(3): 
   self.t(quad(-125+i*35,-65,35,40),12 if i%2 else 4,x,y,s)
   self.t(quad(20+i*35,-65,35,40),4 if i%2 else 12,x,y,s)
  if ornate:
   for px,py in [(0,-108),(-100,-45),(100,-45),(0,104)]: 
    X,Y=transform([(px,py)],x,y,s)[0];self.jewel(X,Y,15*s,6)
   self.e(x,y-45*s,18*s,18*s,3)
 def heart(self,x,y,s,c=6):
  self.t(bez([(0,40),(-94,-17),(-49,-77),(0,-32),(49,-77),(94,-17),(0,40)]),c,x,y,s)
 def butterfly(self,x,y,s=1,rot=0):
  for mirror in (False,True):
   self.t(bez([(0,-5),(18,-67),(80,-57),(55,-12),(46,12),(20,12),(0,-5)]),7,x,y,s,rot,mirror)
   self.t(bez([(0,0),(50,0),(60,50),(24,44),(8,39),(0,23),(0,0)]),6,x,y,s,rot,mirror)
   self.t(ellipse(32,-24,13,17),4,x,y,s,rot,mirror)
   self.t(ellipse(24,21,10,10),5,x,y,s,rot,mirror)
  self.t(ellipse(0,5,5,28),11,x,y,s,rot)
  for a in [-1,1]:self.line(transform([(0,-18),(a*10,-29),(a*17,-32)],x,y,s,rot),1.8)
 def cloud(self,x,y,s):
  self.t(bez([(-55,15),(-74,-10),(-45,-34),(-24,-21),(-14,-53),(23,-48),(33,-19),(65,-24),(75,5),(55,15),(20,23),(-18,23),(-55,15)]),13,x,y,s)
 def tree(self,x,y,s=1,pine=False):
  self.t(quad(-9,-80,18,80),12,x,y,s)
  if pine:
   for k in range(4): self.t([(-52+k*8,-31-k*30),(0,-110-k*26),(52-k*8,-31-k*30),(0,-20-k*30)],9 if k%2 else 8,x,y,s)
  else:
   for px,py,r in [(-30,-82,37),(30,-95,35),(-5,-130,38),(7,-65,31)]:self.t(ellipse(px,py,r,r*.9),8 if py%2==0 else 9,x,y,s)
   self.line(transform([(0,-20),(0,-100),(-25,-112)],x,y,s),2.5)
 def gift(self,x,y,s=1,c=6):
  self.t(quad(-44,-32,88,64),c,x,y,s);self.t(quad(-9,-32,18,64),4,x,y,s)
  self.t(quad(-49,-43,98,17),7 if c==6 else 6,x,y,s)
  for side in [-1,1]:self.t(bez([(0,-43),(side*16,-82),(side*57,-68),(side*30,-46),(side*20,-39),(side*8,-40),(0,-43)]),4,x,y,s)
 def book(self,x,y,s=1):
  self.t([(-130,-55),(0,-23),(130,-55),(143,51),(0,86),(-143,51)],11,x,y,s)
  self.t([(-119,-49),(0,-15),(0,68),(-119,39)],3,x,y,s)
  self.t([(0,-15),(119,-49),(119,39),(0,68)],13,x,y,s)
  for k in range(4):
   y0=-29+k*17
   for side in (-1,1):self.line(transform([(side*17,y0+20),(side*101,y0-2)],x,y,s),1.7)
 def dove(self,x,y,s=1,flip=False):
  # Outstretched wing composed of individually colourable feathers.
  for i in range(7):
   a=-72+i*13
   self.t(bez([(0,0),(-22,-15),(-26,-80),(0,-99),(23,-74),(20,-20),(0,0)]),13 if i%2 else 3,x-12*s,y-5*s,s,a,flip)
  self.t([(-34,11),(-92,30),(-65,48),(-21,24)],3,x,y,s,0,flip)
  self.t(ellipse(-1,10,45,27),13,x,y,s,0,flip)
  self.t(ellipse(37,-10,22,23),13,x,y,s,0,flip)
  self.t([(53,-11),(77,-2),(54,2)],4,x,y,s,0,flip)
  self.ink(transform(ellipse(43,-16,2.7,2.7),x,y,s,0,flip))
 def sheep(self,x,y,s=1,flip=False):
  for px,py in [(-30,25),(28,25)]:self.t(quad(px,py,9,20),11,x,y,s,0,flip)
  self.t(ellipse(-4,0,43,27),13,x,y,s,0,flip)
  for px,py in [(-30,-9),(-9,-17),(13,-15),(29,-1),(-20,11),(5,10)]:self.t(ellipse(px,py,14,13),3 if px%2 else 13,x,y,s,0,flip)
  self.t(ellipse(42,3,20,21),12,x,y,s,0,flip);self.t(ellipse(40,-16,10,7),11,x,y,s,0,flip)
  self.ink(transform(ellipse(48,0,2.5,2.5),x,y,s,0,flip))
 def person(self,x,y,s=1,robe=7,mantle=1,pose='open',mary=False,halo=True,flip=False):
  # Coordinate origin is face; tunic, folds, hands, hair and facial linework are independent.
  T=lambda pts,c:self.t(pts,c,x,y,s,0,flip)
  E=lambda px,py,rx,ry,c:T(ellipse(px,py,rx,ry),c)
  L=lambda pts,w=2:self.line(transform(pts,x,y,s,0,flip),w)
  if halo:
   for k in range(12):
    a=TAU*k/12;b=a+TAU/12
    T([(65*math.cos(a),65*math.sin(a)),(65*math.cos(b),65*math.sin(b)),(45*math.cos(b),45*math.sin(b)),(45*math.cos(a),45*math.sin(a))],4 if k%2 else 3)
  T([(-37,45),(-65,91),(-82,235),(0,254),(82,235),(65,91),(37,45)],robe)
  for k in range(4):
   q=-65+k*32;T([(q*.42,70),(q+7,227),(q+30,240),(q*.25+12,92)],robe if k%2 else mantle)
  if pose=='open':
   for side in [-1,1]:
    T([(side*38,52),(side*84,74),(side*124,40),(side*142,54),(side*102,125),(side*54,115)],mantle)
    E(side*139,40,17,12,10)
  elif pose=='pray':
   T([(-55,66),(-65,122),(-18,134),(1,97),(-20,78)],mantle);T([(55,66),(65,122),(17,134),(-1,97),(20,78)],mantle)
   T([(-20,100),(-13,69),(0,47),(8,57),(6,92),(-5,114)],10);T([(21,100),(14,73),(4,48),(-2,58),(0,92),(8,112)],10)
   L([(-1,59),(-5,91)],1.4)
  elif pose=='hold':
   T([(-48,63),(-61,120),(8,148),(31,123),(-15,99)],mantle);T([(48,63),(61,116),(10,143),(-12,124),(17,99)],mantle)
   E(-7,127,22,12,10);E(18,127,22,12,10)
  elif pose=='staff':
   T([(-52,55),(-67,98),(-105,118),(-93,142),(-37,132),(-25,85)],mantle);E(-105,128,13,16,10)
   T([(48,60),(56,130),(17,160),(0,139),(23,105)],mantle);E(4,143,20,12,10)
  elif pose=='kneel':
   T([(-54,62),(-63,119),(18,142),(42,120),(-17,96)],mantle);E(30,126,18,10,10)
   T([(20,155),(110,173),(134,231),(37,246),(-57,207)],robe)
  if mary:
   T(bez([(-56,102),(-69,20),(-58,-65),(-5,-65),(61,-69),(76,40),(64,112),(39,85),(29,55),(0,49),(-27,59),(-37,85),(-56,102)]),mantle)
  else:
   T(bez([(-43,48),(-65,-2),(-51,-64),(0,-64),(51,-64),(65,-1),(43,48),(22,62),(-18,62),(-43,48)]),11)
  E(0,0,32,43,10)
  if not mary:
   T(bez([(-29,12),(-25,36),(-22,49),(0,53),(21,50),(27,33),(30,12),(13,29),(-14,29),(-29,12)]),11)
   L([(-28,-25),(-12,-35),(2,-35),(27,-22)],2.5)
  else:L([(-28,-23),(-7,-37),(23,-24)],2)
  for side in [-1,1]:
   L([(side*22,-8),(side*15,-11),(side*8,-8)],2.2)
   self.ink(transform(ellipse(side*15,-5,2.2,2.2),x,y,s,0,flip))
  L([(0,-3),(-3,9),(4,11)],1.5);L([(-9,20),(0,23),(9,20)],1.8)
 def staff(self,x,y,s=1):
  self.t(quad(-5,-130,10,260),12,x,y,s)
  self.t(bez([(-5,-125),(-15,-175),(51,-180),(51,-130),(51,-102),(21,-94),(13,-118),(30,-103),(39,-123),(33,-135),(25,-150),(7,-144),(5,-125)]),12,x,y,s)
 def candle(self,x,y,s=1):
  self.t(quad(-29,-68,58,155),3,x,y,s);self.t(quad(5,-68,24,155),4,x,y,s)
  self.t(bez([(0,-80),(-45,-109),(5,-135),(0,-178),(43,-137),(44,-98),(0,-80)]),5,x,y,s)
  self.t(bez([(0,-83),(-22,-103),(2,-123),(2,-145),(24,-115),(21,-94),(0,-83)]),4,x,y,s)
  self.t(ellipse(0,90,52,13),12,x,y,s)
 def chalice(self,x,y,s=1):
  self.t(bez([(-63,-75),(-56,-11),(-31,12),(0,12),(31,12),(56,-11),(63,-75)]),4,x,y,s)
  self.t(ellipse(0,-74,63,12),6,x,y,s)
  self.t(quad(-10,10,20,64),5,x,y,s);self.t(ellipse(0,80,47,13),4,x,y,s)
 def grapes(self,x,y,s=1):
  for j,n in enumerate([4,3,2,1]):
   for i in range(n): self.t(ellipse((i-(n-1)/2)*28,j*25,15,15),7 if (j+i)%2 else 6,x,y,s)
  for r in [-50,50]:px,py=transform([(r*.55,-26)],x,y,s)[0];self.leaf(px,py,s*.8,r,8)
 def manger(self,x,y,s=1):
  self.t([(-82,-10),(82,-10),(57,34),(-57,34)],12,x,y,s)
  self.t([(-53,31),(-32,31),(-55,76),(-75,76)],11,x,y,s);self.t([(53,31),(32,31),(55,76),(75,76)],11,x,y,s)
  for k in range(6):self.t([(-70+k*24,-9),(-57+k*24,-30),(-47+k*24,-8)],4,x,y,s)
  self.t(ellipse(0,-39,54,25),13,x,y,s,-7);self.t(ellipse(-34,-45,20,19),10,x,y,s)
  self.ink(transform([(-39,-47),(-35,-45),(-30,-47)],x,y,s))
  for k in range(3):self.line(transform([(-5+k*14,-57),(3+k*14,-22)],x,y,s),1.8)
 def bloomfield(self,y=485,n=7,seed=0):
  for i in range(n):
   x=43+(394/(n-1))*i;Y=y+self.r.randint(-24,22);r=self.r.uniform(18,28)
   self.branch(x,Y+48,(-1)**i*15,.62,8);self.flower(x,Y,r,5+i%3,(6,7,5)[i%3],4,phase=i*.3)
 def wreath(self,x,y,rx,ry,n=16,flowers=True):
  for i in range(n):
   a=TAU*i/n;px=x+rx*math.cos(a);py=y+ry*math.sin(a)
   self.leaf(px,py,1.05,math.degrees(a)+35,8 if i%2 else 9)
   if i%3==0:
    if flowers:self.flower(px,py,25,5,6 if i%2 else 7,4,i*.3)
    else:self.e(px,py,12,12,6)
 def finish(self):
  # Each numbered region must retain a genuinely visible, clickable interior after overpainting.
  # Render exact same polygons at 2x; choose maximally-inscribed label location in visible fill.
  im=Image.new('I',(W*2,H*2),0);draw=ImageDraw.Draw(im)
  for i,(pts,c) in enumerate(self.shapes,1):
   draw.polygon([(round(x*2),round(y*2)) for x,y in pts],fill=i)
  arr=np.asarray(im);out=[];skipped=0
  # Clip every detail to the shapes below it so branch/river ink cannot cover a later figure.
  details=[]; ink_mask=Image.new('L',(W*2,H*2),0); ink_draw=ImageDraw.Draw(ink_mask)
  for detail in self.details:
   pts=detail['pts'];z=detail['z'];stroke=detail['stroke'];width=detail['width'];fill=detail['fill']
   def visible(x,y):
    ix=min(W*2-1,max(0,round(x*2)));iy=min(H*2-1,max(0,round(y*2)))
    return arr[iy,ix]<=z
   def add_line(group):
    if len(group)<2:return
    details.append(dict(d=path(group,False),fill='none',stroke=stroke,width=width))
    ink_draw.line([(round(x*2),round(y*2)) for x,y in group],fill=255,width=max(2,round(width*2)))
   if fill!='none':
    x=sum(p[0] for p in pts)/len(pts);y=sum(p[1] for p in pts)/len(pts)
    if visible(x,y):
     details.append(dict(d=path(pts),fill=fill,stroke=stroke,width=width))
     ink_draw.polygon([(round(x*2),round(y*2)) for x,y in pts],fill=255)
   else:
    group=[]
    for a,b in zip(pts,pts[1:]):
     n=max(1,math.ceil(math.dist(a,b)/1.5))
     for j in range(n+1):
      t=j/n;x=a[0]*(1-t)+b[0]*t;y=a[1]*(1-t)+b[1]*t
      if visible(x,y):group.append((x,y))
      else:add_line(group);group=[]
    add_line(group)
  ink_clear=distance_transform_edt(np.asarray(ink_mask)==0)
  for i,(pts,c) in enumerate(self.shapes,1):
   x0=max(0,int(min(x for x,y in pts)*2)-1);y0=max(0,int(min(y for x,y in pts)*2)-1)
   x1=min(W*2,int(max(x for x,y in pts)*2)+2);y1=min(H*2,int(max(y for x,y in pts)*2)+2)
   mask=arr[y0:y1,x0:x1]==i
   if not mask.any():continue
   dt=distance_transform_edt(np.pad(mask,1))[1:-1,1:-1]
   radmax=float(dt.max())/2
   if radmax<4.6:continue
   # Move labels off fine facial and decorative strokes wherever the interior permits it.
   score=np.minimum(dt,ink_clear[y0:y1,x0:x1]*1.35)
   iy,ix=np.unravel_index(score.argmax(),score.shape)
   if dt[iy,ix]<9.2:iy,ix=np.unravel_index(dt.argmax(),dt.shape)
   rad=float(dt[iy,ix])/2
   if rad<4.6:
    # tiny decorative slivers omitted as regions; they remain as noninteractive linework only
    skipped+=1;continue
   out.append(dict(d=path(pts),c=c,id=len(out),x=round((x0+ix)/2,1),y=round((y0+iy)/2,1),size=round(min(15,max(8,rad*1.48)),1)))
  # Recompute labels after removing tiny decorative slivers.
  used=sorted({r['c'] for r in out});pal=[self.palette[c] for c in used]
  for r in out:r['c']=used.index(r['c'])
  return pal,out,details
def scenery(a,night=False,river=False,sun=True):
 a.sky('night' if night else 'day');a.land(river)
 if night:
  for x,y,r in [(72,65,12),(168,45,10),(293,82,12),(390,51,11),(423,135,12),(115,190,9)]:a.star(x,y,r)
 else:
  
  if sun:a.sun(390,89,42)
  a.cloud(100,96,.85);a.cloud(251,148,.75)
def glass(a,variant=0):
 a.sky('rose',540)
 a.arch(240,186,398,500,(0,7,4) if variant%2==0 else (1,9,3))
 for x in (59,421):
  for y in (230,310,390,470):a.jewel(x,y,23,6 if variant%2 else 4)
def scene(k,a):
 if k==1:
  scenery(a,river=True);a.tree(83,395,.83);a.tree(425,423,.9);a.person(235,176,1.15,3,7,'open');a.bloomfield(494,7)
 elif k==2:
  scenery(a,True)
  a.tree(85,405,1.18,True);a.tree(399,413,1.15,True)
  for x,y in [(82,236),(110,292),(65,338),(382,238),(418,302),(376,349)]:a.e(x,y,12,12,6)
  a.cross(235,270,1.05,True);a.star(235,89,32,4)
  for x,y,s,c in [(91,478,.8,6),(175,495,.86,7),(303,482,.9,6),(390,490,.8,1)]:a.gift(x,y,s,c)
 elif k==3:
  glass(a,1);a.wreath(240,280,140,201,20)
  a.cross(240,274,1.32,True)
  for x,y in [(201,196),(277,403),(115,276),(366,276)]:a.flower(x,y,22,7,6)
 elif k==4:
  scenery(a);a.person(241,190,1.09,3,7,'pray',False);a.dove(92,158,.65);a.dove(389,151,.65,True)
  a.bloomfield(495,8)
 elif k==5:
  glass(a);a.star(240,105,57,4);a.gift(240,285,2.1,6)
  a.gift(108,431,.88,7);a.gift(365,431,.88,1);a.branch(65,385,-26,1.2);a.branch(415,385,26,1.2)
  a.flower(240,470,45,8,6)
 elif k==6:
  glass(a);a.cross(240,286,1.13,True)
  # Crown of kingship with gem-set points.
  a.p([(140,149),(127,77),(190,112),(240,60),(290,112),(353,77),(340,149)],4)
  a.rect(140,149,200,31,5)
  for x in [162,202,240,278,318]:a.jewel(x,163,12,6 if x%2 else 7)
  a.book(240,444,.78);a.branch(73,471,-15,.95);a.branch(407,471,15,.95)
 elif k==7:
  glass(a,1);a.dove(237,215,2.05);a.book(240,413,1.3)
  for x,y,r in [(100,337,26),(375,337,26),(95,484,28),(385,484,26)]:a.flower(x,y,r,6,6)
  a.branch(74,390,-26,1);a.branch(406,390,26,1)
 elif k==8:
  glass(a);a.candle(115,270,.9);a.chalice(293,318,1.35);a.grapes(145,403,1.0);a.book(300,474,.75)
  for x,y in [(73,475),(415,389),(414,480)]:a.flower(x,y,24,5,7)
 elif k==9:
  scenery(a,False,True,False);a.cross(130,283,.74);a.sun(304,126,50);a.butterfly(337,282,.88,-12)
  a.bloomfield(482,8);a.flower(246,402,40,7,6)
 elif k==10:
  glass(a,1);a.person(239,179,1.07,3,6,'hold')
  a.heart(244,333,.61,6)
  for x,y in [(82,355),(398,355),(73,444),(407,444),(151,475),(330,475)]:a.flower(x,y,35,7,6);a.branch(x,y+53,0,.67)
 elif k==11:
  glass(a);a.cross(240,270,1.21,True)
  # Fortress emblem, shelter and refuge.
  for x in [105,303]:
   a.rect(x,384,73,87,12)
   for j in range(3):a.rect(x+j*26,365,18,24,4)
  a.rect(178,417,125,54,12);a.e(240,458,32,42,0)
  a.wreath(240,263,160,182,16,False)
 elif k==12:
  glass(a,1);a.person(240,192,1.15,7,1,'pray',True)
  a.cross(240,84,.36,True);a.bloomfield(493,7)
 elif k==13:
  scenery(a,False,True,False);a.sun(235,110,62)
  a.cross(240,282,.95)
  for x,y in [(88,386),(391,386),(117,472),(363,471),(239,477)]:a.flower(x,y,41,7,7 if x%2 else 6);a.branch(x,y+50,0,.7)
 elif k==14:
  glass(a);a.cross(240,214,.83,True)
  # Two original stylised praying hands with folded sleeves.
  for mirror in (False,True):
   a.t([(-5,-5),(-25,-19),(-55,24),(-60,69),(-22,109),(-3,75)],10,240,334,1.17,0,mirror)
   a.t([(-57,62),(-19,105),(-40,160),(-91,130)],7,240,334,1.15,0,mirror)
   for j in range(3):a.line(transform([(-11-j*9,7+j*10),(-17-j*10,44+j*5)],240,334,1.17,0,mirror),1.7)
  for x,y in [(85,266),(395,266),(85,430),(395,430)]:a.flower(x,y,31,6,6)
 elif k==15:
  glass(a,1);a.heart(240,267,2.1,6);a.cross(240,248,.45,True)
  a.butterfly(111,154,.82,-26);a.butterfly(366,167,.88,28);a.butterfly(113,421,.9,15);a.butterfly(368,412,.85,-20)
  a.wreath(240,288,159,189,16,True)
 elif k==16:
  a.sky('night',350);a.land();a.rect(54,75,372,390,12)
  # Warm cottage: window, decorated tree, family playing round presents.
  a.rect(72,90,336,300,3);a.rect(93,119,103,120,0);a.rect(103,129,40,44,1);a.rect(148,129,39,44,1);a.rect(103,178,40,49,2);a.rect(148,178,39,49,2);a.star(165,151,12)
  a.tree(332,374,1.33,True);a.star(332,114,26)
  for x,y in [(331,187),(306,233),(350,269),(317,311)]:a.e(x,y,12,12,6)
  a.person(122,269,.62,7,6,'hold',True,False);a.person(238,264,.6,12,3,'hold',False,False,True);a.person(183,365,.35,1,3,'hold',False,False)
  for x,y,s in [(120,471,.65),(240,481,.73),(357,466,.81)]:a.gift(x,y,s,6 if x%2 else 1)
 elif k==17:
  scenery(a,False,True);a.tree(85,380,.87);a.cross(379,256,.71);a.staff(146,309,.95)
  a.person(229,175,1.0,3,12,'staff');a.sheep(107,459,.8);a.sheep(308,453,.84,True);a.sheep(396,494,.65)
  a.bloomfield(509,6)
 elif k==18:
  scenery(a,False,True);a.tree(410,382,.78);a.staff(311,301,.91);a.person(216,181,1.02,3,1,'staff',False,True,True)
  for x,y,s,flip in [(82,414,.66,False),(135,476,.86,True),(323,445,.82,False),(392,500,.76,True)]:a.sheep(x,y,s,flip)
  a.bloomfield(515,6)
 elif k==19:
  scenery(a);a.tree(75,402,.75);a.tree(407,382,.65);a.person(240,175,1.12,3,1,'open')
  a.butterfly(78,290,.62,12);a.butterfly(404,290,.65,-12);a.bloomfield(489,9)
 elif k==20:
  glass(a);a.star(240,102,39);a.gift(240,330,1.8,7)
  a.manger(240,217,.92)
  for x,y in [(80,169),(400,169),(91,437),(389,437)]:a.flower(x,y,28,6,6)
  a.gift(116,459,.65,6);a.gift(364,459,.65,6)
 elif k==21:
  glass(a,1);a.person(240,186,1.08,13,7,'hold')
  a.e(240,414,73,68,1);a.p([(175,395),(192,372),(218,362),(239,380),(225,405),(209,409),(205,446),(188,435)],8);a.p([(265,356),(287,371),(303,393),(278,411),(286,434),(261,466),(243,452),(251,429),(238,411),(252,386)],8)
  for x,y in [(93,169),(386,169),(90,416),(389,416)]:a.flower(x,y,27,6,6)
 elif k==22:
  scenery(a,True);a.p([(58,245),(240,71),(422,245)],12);a.p([(78,242),(240,100),(402,242)],4)
  for x in [80,380]:a.rect(x,244,20,256,12)
  a.star(240,56,28,4)
  a.person(315,261,.77,7,1,'kneel',True,True,True);a.manger(161,425,.95)
  a.sheep(348,493,.65);a.bloomfield(520,5)
 elif k==23:
  glass(a,1);a.cross(240,247,1.05,True);a.butterfly(349,170,.92,20);a.butterfly(124,328,.75,-25)
  for x,y,r in [(100,455,39),(195,446,42),(284,468,40),(390,429,35)]:a.branch(x,y+50,0,.8);a.flower(x,y,r,7,6 if x%2 else 7)
 elif k==24:
  scenery(a,True);a.star(239,86,38);a.tree(70,414,.92,True);a.tree(408,420,.97,True)
  a.person(240,174,1.08,3,7,'open');a.gift(91,478,.71,6);a.gift(386,478,.72,6);a.bloomfield(500,5)
 a.border()
# Each reference image has exactly one distinct new illustration.
# Quotes are faithful public-domain WEB British Edition text, with excerpts labelled.
META=[
('welcome-rest','Come to Me and Find Rest','Matthew 11:28','Come to me, all you who labour and are heavily burdened, and I will give you rest.','MAT11.htm'),
('christmas-cross-evergreen','Christmas at the Cross','Isaiah 9:6','For a child is born to us. A son is given to us; and the government will be on his shoulders. His name will be called Wonderful Counsellor, Mighty God, Everlasting Father, Prince of Peace.','ISA09.htm'),
('floral-name-cross','The Name Above Every Name','Philippians 2:10–11 (excerpt)','at the name of Jesus every knee should bow, of those in heaven, those on earth, and those under the earth, and that every tongue should confess that Jesus Christ is Lord, to the glory of God the Father.','PHP02.htm'),
('jesus-prayer-garden','Jesus at Prayer','Mark 1:35','Early in the morning, while it was still dark, he rose up and went out, and departed into a deserted place, and prayed there.','MRK01.htm'),
('christmas-gift','The Gift of Christ','Luke 2:11',None,None),
('christ-lord-crown','Jesus Christ Is Lord','Philippians 2:11 (excerpt)','and that every tongue should confess that Jesus Christ is Lord, to the glory of God the Father.','PHP02.htm'),
('dove-word','The Spirit and the Word','Mark 1:10','Immediately coming up from the water, he saw the heavens parting and the Spirit descending on him like a dove.','MRK01.htm'),
('bread-wine-light','Bread, Wine and Light','John 6:35 (excerpt)','I am the bread of life. Whoever comes to me will not be hungry, and whoever believes in me will never be thirsty.','JHN06.htm'),
('comfort-through-sorrow','Comfort in Times of Sorrow','Psalm 34:18','The LORD is near to those who have a broken heart, and saves those who have a crushed spirit.','PSA034.htm'),
('roses-love-of-christ','The Love of Christ','John 15:12','This is my commandment, that you love one another, even as I have loved you.','JHN15.htm'),
('refuge-fortress-cross','My Refuge and My Fortress','Psalm 91:2','I will say of the LORD, “He is my refuge and my fortress; my God, in whom I trust.”','PSA091.htm'),
('mary-stained-glass-prayer','Mary in Prayer','Luke 1:46–47 (excerpt)',None,None),
('mercies-new-morning','His Mercies Never Fail','Lamentations 3:22–23','It is because of the LORD’s loving kindnesses that we are not consumed, because his mercies don’t fail. They are new every morning. Great is your faithfulness.','LAM03.htm'),
('praying-hands-cross','Pray Without Ceasing','1 Thessalonians 5:17','Pray without ceasing.','1TH05.htm'),
('faith-hope-love','Faith, Hope and Love','1 Corinthians 13:13','But now faith, hope, and love remain—these three. The greatest of these is love.','1CO13.htm'),
('christmas-family-giving','Christmas Together','Acts 20:35 (excerpt)','It is more blessed to give than to receive.','ACT20.htm'),
('shepherd-path-cross','The Shepherd and the Cross','Psalm 23:1',None,None),
('shepherd-green-pastures','The Shepherd of Green Pastures','Psalm 23:1–2 (excerpt)','The LORD is my shepherd; I shall lack nothing. He makes me lie down in green pastures. He leads me beside still waters.','PSA023.htm'),
('jesus-garden-welcome','The Open Arms of Jesus','Matthew 11:28','Come to me, all you who labour and are heavily burdened, and I will give you rest.','MAT11.htm'),
('jesus-gift-world','Jesus Is the Gift','John 3:16','For God so loved the world, that he gave his only born Son, that whoever believes in him should not perish, but have eternal life.','JHN03.htm'),
('christ-overcomes','Take Heart: Christ Overcomes','John 16:33',None,None),
('mary-bethlehem-starlight','Mary and Jesus at Bethlehem','Luke 2:19',None,None),
('cross-butterflies-renewal','Butterflies and the Cross of Renewal','2 Corinthians 5:17',None,None),
('christmas-new-year-blessing','Christmas and New Year Blessings','Luke 2:11',None,None),
]
def run():
 m=json.loads((DIST/'artwork_manifest.json').read_text())
 old=m['pages'][:13]
 assert len(old)==13 and sum(len(p['regions']) for p in old)==1170
 known={p['ref']:(p['verse'],p['source']) for p in old}
 for k,(id,title,ref,verse,source) in enumerate(META,1):
  if verse is None:verse,source=known[ref]
  pal=[DAY,NIGHT,ROSE,EARTH][[0,1,2,0,1,1,2,3,0,2,1,2,0,2,2,1,3,0,0,1,2,1,2,1][k-1]]
  a=Art(5147+k*37,pal);scene(k,a);palette,regions,details=a.finish()
  assert len(regions)>65,(id,len(regions))
  page=dict(id=id,title=title,ref=ref,verse=verse,source=source,palette=palette,regions=regions,details=details)
  if k==7:page['related']=[dict(ref='Psalm 119:105',verse='Your word is a lamp to my feet, and a light for my path.',source='PSA119.htm')]
  if k==24:page['related']=old[9]['related']
  if k==22:page['related']=old[11]['related']
  if k==23:page['related']=old[8]['related']
  if k==21:page['related']=old[12]['related']
  old.append(page)
  for mode in ('numbered','preview'):
   parts=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 560"><title>{html.escape(title)}</title><desc>Original CC0-1.0 vector artwork, Colours of Scripture v0.5.0</desc>']
   for r in regions:
    fill=palette[r['c']] if mode=='preview' else '#fffdf7'
    parts.append(f'<path d="{r["d"]}" fill="{fill}" stroke="#404744" stroke-width="1.7" stroke-linejoin="round"/>')
   for d in details:parts.append(f'<path d="{d["d"]}" fill="{d["fill"]}" stroke="{d["stroke"]}" stroke-width="{d["width"]}" stroke-linecap="round" stroke-linejoin="round"/>')
   if mode=='numbered':
    for r in regions:parts.append(f'<text x="{r["x"]}" y="{r["y"]}" font-size="{r["size"]}" text-anchor="middle" dominant-baseline="central" font-family="sans-serif" fill="#39433e">{r["c"]+1}</text>')
   parts.append('</svg>')
   if mode=='numbered':(DIST/(id+'-numbered.svg')).write_text(''.join(parts))
   else: 
    
    if '--previews' in sys.argv:
     p=BASE.parent.parent/'previews';p.mkdir(exist_ok=True);(p/(f'{k:02d}-{id}.svg')).write_text(''.join(parts))
  print(k,id,len(regions))
 m['version']=5;m['pages']=old
 (DIST/'artwork_manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
 app=(DIST/'index.html').read_text();app=re.sub(r'const pages=\[.*?\];\nconst \$',lambda _:'const pages='+json.dumps(old,ensure_ascii=False,separators=(',',':'))+';\nconst $',app,flags=re.S)
 app=app.replace('v0.4.0','v0.5.0').replace('version 0.4.0','version 0.5.0').replace('thirteen original illustrations','37 original illustrations').replace('private prototype','public beta')
 (DIST/'index.html').write_text(app)
 print('TOTAL',len(old),sum(len(p['regions']) for p in old))
if __name__=='__main__':run()
