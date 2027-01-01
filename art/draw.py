"""Minflair Edge, 1920 × 1080. Requires Pillow, numpy, Noto Sans. Run here."""
from PIL import Image,ImageDraw,ImageFilter,ImageFont
import numpy as np
from math import *
from pathlib import Path
import random
rng=random.Random(511)
W,H=1920,1080
Y,X=np.ogrid[0:H,0:W]
cx,cy=1430,410
def bloom(x,y,rx,ry):
    return np.exp(-((X-x)/rx)**2-((Y-y)/ry)**2)[:,:,None]
rgb=(np.zeros((H,W,3)) + [14,12,22]+bloom(cx,cy,650,590)*[38,23,49]+bloom(1570,750,600,300)*[110,56,48]+bloom(cx,cy,295,280)*[122,56,56]+bloom(cx,cy,120,120)*[52,38,19]+bloom(310,350,460,410)*[9,6,12])
rgb+=np.random.default_rng(42).normal(0,0.82,(H,W,1))
im=Image.fromarray(np.uint8(np.clip(rgb,0,255)))
def painter():return ImageDraw.Draw(im,'RGBA')
d=painter()
for _ in range(500):
    x=rng.randint(760,W); y=rng.randint(0,930)
    r=rng.choices([0,1,2],[60,38,2])[0]
    if x<955 and y>240:continue
    a=rng.randrange(35,145); d.ellipse((x-r,y-r,x+r+1,y+r+1),fill=(255,231,211,a))
for R in [266,310,442]:
    d.ellipse((cx-R,cy-R,cx+R,cy+R),outline=(254,205,185,42 if R==310 else 22))
for i in range(96):
    t=i*2*pi/96
    def pos(r):return cx+r*cos(t),cy+r*sin(t)
    d.line([pos(310),pos(317 if i%4==0 else 313)],fill=(253,199,179,93))
# Shape measured from AnimatedMinflair.qml, sampled quadratics
def star(x,y,r,angle=0):
    pts=[]
    for i in range(4):
        a=i*pi/2+angle
        for xx,yy in [(-2,-2)]+[(.8*t-.4,-9.5-2.6*t*(1-t)) for t in np.linspace(0,1,15)]:
            pts.append((x+(xx*cos(a)-yy*sin(a))*r/10.15,y+(xx*sin(a)+yy*cos(a))*r/10.15))
    return pts
def mask(x,y,r,angle):
    v=Image.new('L',(W*2,H*2)); ImageDraw.Draw(v).polygon(star(x*2,y*2,r*2,angle),fill=255)
    return v.resize((W,H),Image.Resampling.LANCZOS)
def emblem(x,y,r,glow=False):
    a=mask(x,y,r,pi/4); b=mask(x,y,r,0)
    if glow:
        blur=b.filter(ImageFilter.GaussianBlur(25))
        im.paste('#ffb585',mask=blur.point(lambda p:p*.5))
    im.paste('#ffc7b6',mask=a.point(lambda p:p*.4))
    gradient=np.broadcast_to(np.array([255,246,209])+(np.clip((Y-y)/r,-1,1)[:,:,None]+1)*[-6,-38,-25],(H,W,3))
    im.paste(Image.fromarray(np.uint8(gradient)),mask=b)
emblem(cx,cy,213,True)
d=painter()
for x,y,r in [(1192,212,7),(1769,319,11),(1103,506,14),(1599,109,6),(1884,546,6),(1017,151,4),(1608,558,5)]:
    d.polygon(star(x,y,r),fill='#ffdaca')
# Polygonal ridgelines recall the original rice wallpaper.
for color,points in [
('#754453',[(670,989),(910,854),(1032,733),(1079,748),(1210,668),(1386,762),(1521,694),(1600,727),(1791,605),(1920,652)]),
('#502e48',[(670,999),(816,928),(1063,798),(1130,808),(1298,719),(1492,808),(1581,781),(1714,813),(1920,706)]),
('#322036',[(660,1053),(706,1040),(1010,866),(1100,896),(1241,816),(1470,910),(1630,813),(1728,837),(1920,766)]),
('#20182d',[(480,1080),(950,957),(1130,923),(1273,985),(1538,883),(1647,922),(1835,858),(1920,914)]),
('#100e19',[(673,1080),(1164,1013),(1237,1030),(1452,972),(1598,1003),(1810,928),(1920,958)])]:
    d.polygon(points+[(1920,1080),(points[0][0],1080)],fill=color)
im.paste('#100e19',mask=Image.fromarray(np.uint8(np.broadcast_to(np.clip((1230-X)/495,0,1)*np.clip((Y-640)/200,0,1)*255,(H,W)))))
def font(sz,wt='Regular'):return ImageFont.truetype('/usr/share/fonts/noto/NotoSans-'+wt+'.ttf',sz)
def text(x,y,t,size,color,weight='Regular'):
    d.text((x,y),t,font=font(size,weight),anchor='lm',fill=color)
emblem(174,151,23)
d=painter()
text(214,149,'Minflair',29,'#ebbdc8','Bold')
text(150,243,'Выбор системы',59,'#fff2eb','Bold')
for x,key,txt in [(154,'↑  ↓','Выбор'),(353,'Enter','Запуск')]:
    w=76 if x>200 else 68
    d.rounded_rectangle((x,936,x+w,976),radius=11,fill='#211d29',outline='#39303d')
    if x>200: d.text((x+w/2,955),key,font=font(19),anchor='mm',fill='#e8c1c6')
    else:
        for px,k in [(177,1),(199,-1)]:
            d.line((px,956+8*k,px,956-8*k),fill='#e8c1c6',width=2)
            d.line([(px-6,956-2*k),(px,956-8*k),(px+6,956-2*k)],fill='#e8c1c6',width=2)
    text(x+w+14,954,txt,21,'#bdb1c4')
im.save('sky.png')
def nine():
    s=4; n=64*s
    box=Image.new('RGBA',(n,n)); bd=ImageDraw.Draw(box)
    bd.rounded_rectangle((0,0,n-1,n-1),radius=20*s,fill='#462f40',outline='#966675',width=s)
    box=box.resize((64,64),Image.Resampling.LANCZOS)
    for i,ns in enumerate([['nw','n','ne'],['w','c','e'],['sw','s','se']]):
        for j,k in enumerate(ns):
            b=[0,21,43,64]; y=[0,1,63,64]
            box.crop((b[j],y[i],b[j+1],y[i+1])).save('pick_'+k+'.png')
nine()
Path('icons').mkdir(exist_ok=True)
for nm in ['arch','windows']:
    v=Image.new('RGBA',(256,256)); q=ImageDraw.Draw(v)
    if nm=='windows':
        for x in (24,138):
            for y in (24,138):q.rectangle((x,y,x+94,y+94),fill='#e7b6c0')
    else:
        q.polygon([(128,9),(83,96),(128,132),(76,111),(10,240),(92,199),(165,199),(246,240),(206,165),(167,145),(199,154)],fill='#e7b6c0')
        q.ellipse((100,145,156,228),fill=(0,0,0,0))
    v.resize((32,32),Image.Resampling.LANCZOS).save('icons/'+nm+'.png')
