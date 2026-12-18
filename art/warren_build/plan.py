import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.interpolate import splprep, splev
SC=2; W,H=1536,1024
def smooth(pts,closed=True,n=200):
    p=np.array(pts,float)
    if closed: p=np.vstack([p,p[:1]])
    tck,_=splprep([p[:,0],p[:,1]],s=0,per=closed,k=min(3,len(p)-1))
    x,y=splev(np.linspace(0,1,n),tck); return [(a*SC,b*SC) for a,b in zip(x,y)]
im=Image.new('RGB',(W*SC,H*SC),(38,52,34)); d=ImageDraw.Draw(im)
F=lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s*SC)
Fr=lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',s*SC)
# wild ground texture: scattered trees/rocks dots
rng=np.random.default_rng(3)
for _ in range(900):
    x,y=rng.integers(0,W),rng.integers(0,H); r=rng.integers(5,11)
    d.ellipse([(x-r)*SC,(y-r)*SC,(x+r)*SC,(y+r)*SC],fill=(28+rng.integers(0,12),44+rng.integers(0,14),26))
# river bend: enters NE, runs down the east, curves across the south, leaves SW
river=smooth([(1536,150),(1440,260),(1390,420),(1400,600),(1340,780),(1180,900),(900,960),(600,975),(300,960),(0,990),(0,1024),(1536,1024)],closed=True,n=400)
d.polygon(river,fill=(46,86,110))
riverbank=smooth([(1536,150),(1440,260),(1390,420),(1400,600),(1340,780),(1180,900),(900,960),(600,975),(300,960),(0,990)],closed=False,n=300)
d.line(riverbank,fill=(90,80,62),width=8*SC)
# the Warren's outline: a fan of land sliding down to the river bend, wild ground left all round it
town=smooth([(520,70),(760,40),(980,70),(1110,60),(1240,110),(1280,250),(1230,360),(1280,470),(1250,620),(1300,760),(1180,860),(940,900),(700,930),(470,940),(260,905),(160,820),(190,700),(130,600),(170,470),(140,330),(200,200),(330,130)],n=500)
d.polygon(town,fill=(58,50,42))
# gullies and rock between the terraces are this dark ground; each district sits on its own terrace
T={5:(196,180,140),4:(170,150,112),3:(140,122,92),2:(112,98,76),1:(88,76,60)}
def blob(cx,cy,rx,ry,wob,seed,n=11):
    r=np.random.default_rng(seed); pts=[]
    for k in range(n):
        a=2*np.pi*k/n; f=1+wob*(r.random()-0.5)
        pts.append((cx+rx*f*np.cos(a),cy+ry*f*np.sin(a)))
    return pts
terr=[
 (1,[(470,820),(640,800),(780,830),(880,880),(760,920),(560,925),(420,890)]),            # Rag Camp mud flats
 (1,[(180,820),(300,800),(330,880),(230,905),(170,870)]),                                 # Sim's sewer bank
 (2,blob(390,720,170,70,0.35,4)),                                                         # Lower Street
 (2,blob(1040,760,210,85,0.3,5)),                                                         # Docks quay
 (3,blob(300,520,150,75,0.35,6)),                                                         # Ink Lane
 (3,blob(760,480,190,135,0.25,7,14)),                                                     # Market basin
 (3,blob(1120,420,135,85,0.35,8)),                                                        # East Shelf
 (4,blob(300,260,150,100,0.35,9)),                                                        # Tinkers' Knoll
 (4,blob(720,170,170,95,0.3,10)),                                                         # Gate Quarter
 (5,blob(1130,180,85,65,0.3,11)),                                                         # watchtower knob
]
for lv,pts in terr:
    poly=smooth(pts,n=300)
    d.polygon(poly,fill=T[lv])
    d.line(poly+[poly[0]],fill=(48,44,40),width=6*SC)
# necks where a lane crosses between two terraces of the same height
for pts in ([(470,470),(600,450),(600,500),(470,530)], [(930,410),(1000,400),(1000,450),(930,460)], [(540,700),(820,720),(820,770),(540,760)]):
    d.polygon(smooth(pts,n=60),fill=T[3] if pts[0][1]<600 else T[2])
# rocks in the gullies
for (x,y,r) in [(520,330,34),(980,280,30),(560,620,40),(930,620,36),(170,420,30),(1250,300,26),(820,760,0),(150,640,28),(1240,560,30)]:
    if r: d.ellipse([(x-r)*SC,(y-r*0.7)*SC,(x+r)*SC,(y+r*0.7)*SC],fill=(80,80,76),outline=(40,40,38),width=2*SC)
# roads
def road(pts,w,col,dash=False):
    pl=smooth(pts,closed=False,n=200)
    if not dash: d.line(pl,fill=col,width=int(w*SC),joint='curve')
    else:
        for i in range(0,len(pl)-1,6): d.line(pl[i:i+3],fill=col,width=int(w*SC))
MAIN=(232,214,170); CROSS=(205,190,150); ALLEY=(150,110,70)
road([(720,60),(730,140),(790,205),(820,262),(780,330),(740,400),(760,480),(720,560),(640,620),(600,690),(700,760),(860,770),(960,800),(980,860)],22,MAIN)   # Gate Street, winding down
road([(170,520),(300,515),(450,500),(600,475),(700,470)],15,CROSS)          # Ink Lane
road([(840,450),(960,430),(1100,415),(1220,400),(1330,360),(1430,330),(1536,320)],15,CROSS)   # East Street to the bridge
road([(200,250),(330,245),(470,240),(560,230),(650,200),(730,150)],12,CROSS)  # upper ledge, a plank bridge over the gully
road([(240,730),(400,725),(560,730),(640,735)],12,CROSS)                       # Lower Street
road([(860,770),(1000,760),(1160,750)],12,CROSS)                               # quay road
road([(560,905),(760,900),(960,885),(1180,860)],10,CROSS)                      # boardwalk
road([(330,330),(320,400),(300,460)],6,ALLEY,True)
road([(1130,480),(1140,560),(1120,680)],6,ALLEY,True)
road([(330,580),(360,660)],6,ALLEY,True)
road([(280,760),(270,820),(300,880)],6,ALLEY,True)
road([(520,770),(540,830),(600,870)],6,ALLEY,True)
road([(200,740),(165,780)],6,ALLEY,True)
road([(620,300),(660,330)],6,ALLEY,True)
# bridge
d.line([(1380*SC,338*SC),(1536*SC,330*SC)],fill=(120,90,60),width=16*SC)
# stairs
stairs=[(1,'',(806,300)),(2,'',(318,395)),(3,'',(660,620)),(4,'',(1130,250)),(5,'',(1135,600)),(6,'',(345,620)),(7,'',(272,800)),(8,'',(975,850)),(9,'',(560,800))]
for n,_,(x,y) in stairs:
    d.rectangle([(x-11)*SC,(y-13)*SC,(x+11)*SC,(y+13)*SC],fill=(90,86,80),outline=(20,18,16),width=2*SC)
    for k in range(-9,10,5): d.line([((x-9)*SC,(y+k)*SC),((x+9)*SC,(y+k)*SC)],fill=(200,195,185),width=2*SC)
    d.ellipse([(x+8)*SC,(y-24)*SC,(x+26)*SC,(y-6)*SC],fill=(240,90,60)); d.text(((x+17)*SC,(y-15)*SC),str(n),font=F(11),fill='white',anchor='mm')
# gate, palisade along the top of the town
d.line(smooth([(330,130),(520,70),(760,40),(980,70),(1110,60)],closed=False,n=100),fill=(110,80,50),width=7*SC)
d.rectangle([700*SC,40*SC,742*SC,70*SC],fill=(80,70,62),outline=(20,18,16),width=2*SC)
# districts
def label(t,x,y,s=19,c=(250,240,215)):
    d.text((x*SC+2*SC,y*SC+2*SC),t,font=F(s),fill=(15,12,10),anchor='mm'); d.text((x*SC,y*SC),t,font=F(s),fill=c,anchor='mm')
label('GATE QUARTER',720,170); label("TINKERS' KNOLL",300,280); label('MARKET',760,520,22); label('INK LANE',300,555)
label('EAST SHELF',1120,455); label('LOWER STREET',400,762,17); label('DOCKS',1060,790); label('RAG CAMP',660,860,17)
label("Nell's alley",170,800,13,(230,210,255)); label('river',1250,960,16,(170,210,230)); label('road out',1470,300,13)
label('to the town',720,24,13)
# mentors
def poi(t,x,y,col):
    d.ellipse([(x-9)*SC,(y-9)*SC,(x+9)*SC,(y+9)*SC],fill=col,outline=(15,12,10),width=2*SC)
    d.text(((x+14)*SC,y*SC),t,font=F(13),fill=(255,250,230),anchor='lm',stroke_width=2*SC,stroke_fill=(15,12,10))
poi('Brack (gate post)',748,112,(200,60,50)); poi("Hob's workshop + scrap",230,215,(230,140,40)); poi("Mags's fire",770,460,(255,170,40))
poi("Wren's dome",190,500,(90,220,110)); poi("Sim's sewer outlet",220,860,(90,160,220)); poi('Nell',160,778,(180,140,230))
poi('Crane, piers',1160,860,(160,160,160)); poi('Watchtower',1130,170,(170,120,80))
# legend
L=Image.new('RGB',(W*SC,170*SC),(24,20,18)); ld=ImageDraw.Draw(L)
x=20
ld.text((x*SC,14*SC),'Height (lighter = higher):',font=F(15),fill=(240,230,210))
for k,(lv,nm) in enumerate([(5,'watchtower'),(4,'gate, Tinkers'),(3,'market, Ink Lane, east shelf'),(2,'Lower Street, docks'),(1,'river flats, Rag Camp')]):
    ld.rectangle([(x+k*290)*SC,44*SC,(x+k*290+26)*SC,66*SC],fill=T[lv]); ld.text(((x+k*290+34)*SC,55*SC),nm,font=Fr(14),fill=(230,220,200),anchor='lm')
for k,(col,w,nm) in enumerate([(MAIN,12,'Gate Street: the one main road, winding down from the gate to the docks'),(CROSS,8,'Lanes: Ink Lane, East Street, Lower Street, upper ledge, boardwalk'),(ALLEY,4,'Alleys (mud), squeezed between house clusters')]):
    ld.line([(x*SC,(92+k*24)*SC),((x+40)*SC,(92+k*24)*SC)],fill=col,width=w*SC); ld.text(((x+52)*SC,(92+k*24)*SC),nm,font=Fr(14),fill=(230,220,200),anchor='lm')
ld.text((900*SC,92*SC),'Red numbers: the nine stairs. Dark ground between terraces: gullies and rock',font=Fr(14),fill=(230,220,200),anchor='lm')
ld.text((900*SC,116*SC),'Houses fill every block between roads, packed wall to wall',font=Fr(14),fill=(230,220,200),anchor='lm')
ld.text((900*SC,140*SC),'Poorest lowest and furthest from Gate Street',font=Fr(14),fill=(230,220,200),anchor='lm')
out=Image.new('RGB',(W*SC,(H+170)*SC)); out.paste(im,(0,0)); out.paste(L,(0,H*SC))
out=out.resize((W,H+170),Image.LANCZOS); out.save('out3/Warren new plan.png')
print('ok')
