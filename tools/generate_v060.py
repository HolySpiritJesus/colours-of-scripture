#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Original compositions and deliverable vector art CC0-1.0.
# No source screenshot pixels, paths, app UI, logos, or fonts are incorporated.
import json, re, math, html, sys
from pathlib import Path
from generate_v050 import Art, DAY, NIGHT, ROSE, EARTH, W, H, TAU, ellipse, quad, transform, bez, path, scenery, glass
BASE=Path(__file__).resolve().parents[1]
DIST=BASE/'dist'
AUTUMN=['#424C77','#648DAD','#AEC6C9','#FAE5BC','#DAB052','#BA7449','#B14E45','#84749B','#ACA65C','#66784D','#EBBC95','#714A33','#A47A50','#FFF5DC']
WINTER=['#293E69','#7295BD','#CBDEE2','#F3E8C7','#E5BC5C','#DC8962','#B64B52','#7867A0','#91B08C','#385E56','#E9B99C','#5A433C','#A88667','#FFFBED']
META=[
 ('servant-king-basin','The Servant King','John 13:14','If I then, the Lord and the Teacher, have washed your feet, you also ought to wash one another’s feet.','JHN13.htm'),
 ('hope-in-jesus','My Hope Is in Jesus','Romans 15:13','Now may the God of hope fill you with all joy and peace in believing, that you may abound in hope in the power of the Holy Spirit.','ROM15.htm'),
 ('seek-jesus-first','Seek Jesus First','Matthew 6:33','But seek first God’s Kingdom and his righteousness; and all these things will be given to you as well.','MAT06.htm'),
 ('love-never-fails','Love Never Fails','1 Corinthians 13:8 (excerpt)','Love never fails.','1CO13.htm'),
 ('jesus-light-for-the-world','Jesus, Light for the World','John 14:6 (excerpt)','I am the way, the truth, and the life. No one comes to the Father, except through me.','JHN14.htm'),
 ('bethlehem-holy-family','A Saviour at Bethlehem','Luke 2:11','For there is born to you today, in David’s city, a Saviour, who is Christ the Lord.','LUK02.htm'),
 ('father-provides','The Father Provides','Psalm 145:15–16','The eyes of all wait for you. You give them their food in due season. You open your hand, and satisfy the desire of every living thing.','PSA145.htm'),
 ('autumn-cross-never-alone','Never Alone — Autumn Cross','Hebrews 13:5 (excerpt)','I will in no way leave you, neither will I in any way forsake you.','HEB13.htm'),
 ('evergreen-cross-of-love','Christmas Cross of Love','John 15:9','Even as the Father has loved me, I also have loved you. Remain in my love.','JHN15.htm'),
 ('autumn-path-faithful-one','The Faithful One in Every Season','Hebrews 13:8','Jesus Christ is the same yesterday, today, and forever.','HEB13.htm'),
 ('winter-heart-of-christ','The Heart of Christ in Winter','John 15:13','Greater love has no one than this, that someone lay down his life for his friends.','JHN15.htm'),
]
# Custom polygon lettering; not derived from fonts or the references.
GLYPHS={
 'J':[(0,0),(6,0),(6,8),(5,10),(1,10),(0,8),(0,6),(2,6),(2,8),(4,8),(4,2),(0,2)],
 'E':[(0,0),(6,0),(6,2),(2,2),(2,4),(5,4),(5,6),(2,6),(2,8),(6,8),(6,10),(0,10)],
 'S':[(1,0),(6,0),(6,2),(2,2),(2,4),(5,4),(6,5),(6,9),(5,10),(0,10),(0,8),(4,8),(4,6),(1,6),(0,5),(0,1)],
 'U':[(0,0),(2,0),(2,8),(4,8),(4,0),(6,0),(6,8),(5,10),(1,10),(0,8)],
}
def lettering(a,y,s=10,colors=(4,5,6,7,3)):
 word='JESUS'; width=(len(word)*7-1)*s;x=(480-width)/2
 for i,ch in enumerate(word):
  # Each letter is one generous interactive shape; rich ornaments are separate around it.
  a.p([(x+(i*7+u)*s,y+v*s) for u,v in GLYPHS[ch]],colors[i])
def ring(a,x,y,r1,r2,n=18,colors=(1,2,3,4,7)):
 for i in range(n):
  b=TAU*i/n;c=TAU*(i+1)/n
  a.p([(x+r2*math.cos(b),y+r2*math.sin(b)),(x+r2*math.cos(c),y+r2*math.sin(c)),(x+r1*math.cos(c),y+r1*math.sin(c)),(x+r1*math.cos(b),y+r1*math.sin(b))],colors[i%len(colors)])
def medal(a,x,y,r):
 a.e(x,y,r,r,3);ring(a,x,y,r-20,r,24)
def rose(a,x,y,r,c=6):
 for i in range(8):
  aa=i*45
  a.t(bez([(0,0),(-r*.55,-r*.4),(-r*.6,-r),(0,-r),(r*.6,-r),(r*.55,-r*.4),(0,0)]),c if i%2 else 5,x,y,1,aa)
 for i in range(5):
  a.t(bez([(0,0),(-r*.3,-r*.18),(-r*.5,-r*.6),(0,-r*.62),(r*.4,-r*.6),(r*.3,-r*.18),(0,0)]),6,x,y,1,72*i+28)
 a.e(x,y,r*.18,r*.18,4)
def ribbon(a,x,y,s=1):
 for side in [-1,1]:
  a.t(bez([(0,0),(side*25,-50),(side*85,-50),(side*87,-7),(side*81,28),(side*33,19),(0,0)]),6,x,y,s)
  a.t([(-5*side,9),(side*25,12),(side*66,100),(side*32,84),(side*12,100)],7,x,y,s)
  a.line(transform([(0,0),(side*56,-14)],x,y,s),2)
 a.e(x,y,14*s,13*s,5)
def maple(a,x,y,s,rot,c):
 pts=[(0,35),(-5,14),(-28,24),(-22,4),(-43,-5),(-25,-15),(-29,-35),(-10,-22),(0,-48),(10,-22),(29,-35),(25,-15),(43,-5),(22,4),(28,24),(5,14)]
 a.t(pts,c,x,y,s,rot);a.line(transform([(0,31),(0,-35)],x,y,s,rot),1.7)
def globe(a,x,y,r):
 a.e(x,y,r,r,1)
 for pts in [[(-.83,-.32),(-.5,-.75),(-.14,-.82),(.03,-.46),(-.17,-.13),(-.34,-.24),(-.49,.02),(-.65,-.07)], [(-.3,-.02),(.01,.11),(.08,.46),(-.12,.85),(-.28,.49),(-.44,.25)],[(.1,-.7),(.47,-.76),(.8,-.43),(.56,-.14),(.28,-.2),(.14,.11),(.25,.38),(.09,.59),(-.02,.2),(.02,-.04)],[(.5,.23),(.79,.34),(.65,.67),(.36,.63)]]:
  a.p([(x+r*u,y+r*v) for u,v in pts],8)
 for yoff in [-.46,0,.46]:a.line([(x-r*.76,y+r*yoff),(x,y+r*yoff+.07*r),(x+r*.76,y+r*yoff)],1.8,'#5B6A6A')
def branch_fruit(a,x,y,s,rot):
 a.branch(x,y,rot,s,8)
 for i in range(3):
  px,py=transform([(15*(-1)**i,-19-i*21)],x,y,s,rot)[0];a.e(px,py,12*s,12*s,6)
def scene(i,a):
 if i==1:
  # Interior in a stone courtyard; seated disciple, kneeling servant, basin.
  a.sky('rose',370);a.land()
  a.arch(240,184,400,306,(0,7,4))
  for x in [71,407]:
   for y in [215,270,325,380]:a.rect(x-16,y,32,50,12)
  a.rect(50,324,140,25,12);a.rect(62,349,18,108,11);a.rect(166,349,18,108,11)
  # Seated disciple, robe folds and bare lower leg extend towards the basin.
  a.person(120,190,.68,7,1,'hold',False,False)
  a.p([(89,348),(161,349),(228,391),(212,421),(159,405),(115,384)],7)
  a.p([(209,412),(225,391),(248,424),(277,438),(275,451),(242,451),(219,435)],10)
  # Christ kneels at right; his forearms reach toward the washing bowl.
  a.person(338,254,.72,3,6,'kneel',False,True,True)
  a.p([(322,327),(302,365),(273,419),(253,430),(244,417),(283,376),(301,334)],6)
  a.e(252,424,17,11,10)
  a.e(243,452,91,30,12);a.e(243,444,76,20,2)
  for x in [190,221,256,286]:a.line([(x-8,443),(x+9,447)],1.9)
  a.p([(304,433),(364,433),(350,479),(292,479)],3)
  for x,y in [(60,486),(137,493),(375,492),(425,490)]:a.flower(x,y,20,6,7);a.branch(x,y+41,0,.65)
 elif i==2:
  a.sky('day',540);medal(a,240,258,190)
  a.sun(240,130,37);a.star(240,130,18,3)
  lettering(a,220,11,(6,4,7,5,6))
  for x,y,rr in [(110,391,36),(191,425,33),(288,430,37),(369,391,33),(239,482,31)]:
   a.branch(x,y+47,(-1)**int(x)*24,.68);rose(a,x,y,rr)
  a.dove(92,150,.52);a.dove(386,154,.55,True)
 elif i==3:
  a.sky('rose',540);a.sun(339,124,52)
  a.cross(126,170,.72,True)
  for x,y,r in [(71,265,22),(128,245,28),(198,272,25),(275,239,28),(350,266,26),(410,244,23)]:
   a.branch(x,y+35,10,.68);a.flower(x,y,r,6,6 if x<240 else 7)
  # Full width geometric name, lower panel.
  a.p([(38,311),(442,311),(442,452),(38,452)],3)
  lettering(a,327,11,(0,6,4,7,5))
  for x in [90,164,240,316,390]:
   a.jewel(x,490,22,4);a.leaf(x,518,.55,55,8)
 elif i==4:
  glass(a,1);medal(a,240,165,124)
  # Dove wings frame the central Christ figure, a symbol of peace; not an angelic depiction.
  a.dove(112,210,1.03);a.dove(362,210,1.03,True)
  a.person(240,191,.98,3,7,'open')
  a.heart(239,424,1.18,6);a.cross(240,406,.34,True)
  for x,y in [(65,380),(415,382),(105,475),(382,475)]:a.branch(x,y+40,0,.71);rose(a,x,y,29,7)
 elif i==5:
  a.sky('night',540);ring(a,240,218,100,182,30,(0,1,2,7,4))
  globe(a,240,210,116);a.cross(240,189,.58,True)
  a.star(240,60,26,4)
  a.p([(38,350),(442,350),(442,482),(38,482)],3);lettering(a,363,11,(0,1,6,7,4))
  for x in [70,144,222,298,372,420]:a.star(x,514,11,4,4)
 elif i==6:
  scenery(a,True,False)
  # Bethlehem stable, Mary and Joseph on opposite sides of the manger.
  a.p([(43,236),(240,91),(437,236),(412,254),(240,134),(68,254)],12)
  for x in [58,401]:a.rect(x,242,20,260,12)
  a.star(240,67,39,4)
  a.person(118,282,.69,7,1,'kneel',True,False,False)
  a.staff(380,321,.69);a.person(348,248,.74,12,3,'hold',False,False)
  a.manger(238,430,1.19)
  a.sheep(103,482,.58);a.sheep(378,482,.59,True)
  for x in [65,152,327,420]:a.star(x,125,8,4)
  for x in [80,400]:a.branch(x,520,0,.68)
 elif i==7:
  scenery(a,False,True)
  # Broad canopy of fruit above an open hand and a basket.
  a.tree(393,403,1.55)
  for x,y in [(300,130),(349,95),(410,134),(443,182),(323,205)]:a.e(x,y,13,13,6)
  a.person(203,190,1.04,3,7,'open');a.dove(77,136,.61);a.dove(335,72,.48,True)
  a.p([(105,444),(205,444),(185,505),(125,505)],12)
  for x,y in [(124,436),(152,429),(186,437),(166,451)]:a.e(x,y,14,14,5);a.leaf(x,y-13,.42,40,8)
  a.line([(129,505),(151,449),(177,505)],2)
  a.bloomfield(508,7)
 elif i==8:
  a.sky('rose',540);medal(a,240,260,187)
  a.cross(240,270,1.22,True);ribbon(a,240,205,.9)
  for j in range(16):
   b=TAU*j/16;maple(a,240+166*math.cos(b),260+173*math.sin(b),.73,math.degrees(b)+65,(4,5,6,8)[j%4])
  for x,y in [(70,79),(410,79),(73,479),(408,479)]:a.flower(x,y,25,6,5);a.branch(x,y+45,0,.6)
 elif i==9:
  scenery(a,True,False);a.tree(90,433,1.34,True);a.tree(390,433,1.34,True)
  a.cross(240,255,1.15,True);ribbon(a,240,208,1)
  for x,y in [(112,156),(369,156),(140,408),(340,405),(240,466)]:a.branch(x,y+42,45 if x<240 else -45,.87);a.flower(x,y,30,7,6)
  a.star(240,79,34)
  for x,y in [(80,493),(397,493)]:a.gift(x,y,.64,7)
 elif i==10:
  scenery(a,False,True,False);a.sun(240,108,46)
  a.tree(90,376,1.12);a.tree(405,374,1.05)
  a.cross(240,252,.85,True)
  for j in range(18):
   x=65+(j%6)*70;y=185+(j//6)*118
   if 185<x<295 and y<360:continue
   maple(a,x,y,.63+(.1 if j%3==0 else 0),(j*47)%360,(4,5,6,7)[j%4])
  for x,y in [(80,485),(166,475),(310,487),(400,466)]:a.flower(x,y,26,6,6);a.branch(x,y+38,-15,.59)
  a.butterfly(334,291,.63,12)
 elif i==11:
  a.sky('night',540);ring(a,240,251,150,202,32,(0,1,2,3,4))
  a.heart(240,255,1.85,6);a.cross(240,245,.74,True)
  for j in range(12):
   angle=TAU*j/12
   x=240+172*math.cos(angle);y=250+172*math.sin(angle)
   a.branch(x,y,math.degrees(angle)+70,.7,8)
   if j%2==0:a.flower(x,y,25,6,6)
  for x,y in [(85,485),(391,485)]:a.tree(x,y,.59,True);a.star(x,y-116,12,4)
  ribbon(a,240,457,.74)
 a.border()
def run():
 m=json.loads((DIST/'artwork_manifest.json').read_text())
 old=m['pages'][:37]
 assert len(old)==37 and sum(len(p['regions']) for p in old)==5404
 allpics=list(old)
 previews=BASE.parent/'new-previews';previews.mkdir(exist_ok=True)
 for i,(id,title,ref,verse,source) in enumerate(META,1):
  a=Art(6029+i*41,[DAY,ROSE,DAY,ROSE,NIGHT,WINTER,EARTH,AUTUMN,WINTER,AUTUMN,WINTER][i-1])
  scene(i,a);palette,regions,details=a.finish()
  assert len(regions)>75,(id,len(regions))
  allpics.append(dict(id=id,title=title,ref=ref,verse=verse,source=source,palette=palette,regions=regions,details=details))
  for mode in ('numbered','preview'):
   parts=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 560"><title>{html.escape(title)}</title><desc>Original CC0-1.0 artwork, Colours of Scripture v0.6.0</desc>']
   for r in regions:
    fill=palette[r['c']] if mode=='preview' else '#fffdf7'
    parts.append(f'<path d="{r["d"]}" fill="{fill}" stroke="#404744" stroke-width="1.7" stroke-linejoin="round"/>')
   for d in details:parts.append(f'<path d="{d["d"]}" fill="{d["fill"]}" stroke="{d["stroke"]}" stroke-width="{d["width"]}" stroke-linecap="round" stroke-linejoin="round"/>')
   if mode=='numbered':
    for r in regions:parts.append(f'<text x="{r["x"]}" y="{r["y"]}" font-size="{r["size"]}" text-anchor="middle" dominant-baseline="central" font-family="sans-serif" fill="#39433e">{r["c"]+1}</text>')
   parts.append('</svg>')
   target=DIST/(id+'-numbered.svg') if mode=='numbered' else previews/(f'{i:02d}-{id}.svg')
   target.write_text(''.join(parts))
  print(i,id,len(regions),flush=True)
 m['version']=6;m['pages']=allpics
 (DIST/'artwork_manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
 app=(DIST/'index.html').read_text()
 app,n=re.subn(r'const pages=\[.*?\];\nconst \$',lambda _:'const pages='+json.dumps(allpics,ensure_ascii=False,separators=(',',':'))+';\nconst $',app,flags=re.S)
 assert n==1
 app=app.replace('v0.5.0','v0.6.0').replace('version 0.5.0','version 0.6.0').replace('37 original illustrations',f'{len(allpics)} original illustrations')
 (DIST/'index.html').write_text(app)
 print('TOTAL',len(allpics),sum(len(p['regions']) for p in allpics),flush=True)
if __name__=='__main__':run()
