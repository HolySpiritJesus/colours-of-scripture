#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
import json, re
from pathlib import Path
from PIL import Image, ImageDraw
P=Path(__file__).resolve().parents[1]/'dist'
m=json.loads((P/'artwork_manifest.json').read_text())
count=0
for page in m['pages'][13:]:
 im=Image.new('I',(960,1120),0);d=ImageDraw.Draw(im)
 for r in page['regions']:
  xy=list(map(float,re.findall(r'-?\d+(?:\.\d+)?',r['d'])))
  pts=list(zip(xy[::2],xy[1::2]))
  d.polygon([(round(x*2),round(y*2)) for x,y in pts],fill=r['id']+1)
 for r in page['regions']:
  assert im.getpixel((round(r['x']*2),round(r['y']*2)))==r['id']+1,(page['id'],r['id'])
  count+=1
 assert (P/(page['id']+'-numbered.svg')).is_file()
print(f'PASS {count} new region label centres are topmost, clickable regions; all newly generated numbered SVG files exist.')
