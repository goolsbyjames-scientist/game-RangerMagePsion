from PIL import Image, ImageDraw, ImageFont
import textwrap
base='/home/user/game-RangerMagePsion/GM-ONLY/maps/ridge-path/'
top=Image.open(base+'hand-player-open.png').convert('RGB')
W=top.width; H=600
side=Image.new('RGB',(W,H),(236,224,196)); d=ImageDraw.Draw(side)
def font(sz): return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf',sz)
F=font(30); f=font(22)
d.text((30,18),"The Hand from the side (looking north)",fill=(60,40,20),font=F)
txt=("An overhang is not a mountain or a cave. The slope steepens into a rock face, and a lip of that rock juts out "
     "over a flat, dry floor: a roof with no front wall. Upright under the lip (~10 ft); it slopes to ~3 ft at the back wall, "
     "~25 ft in. About 40 ft wide.")
y=62
for line in textwrap.wrap(txt,118):
    d.text((30,y),line,fill=(60,40,20),font=f); y+=28
s=8; ox=60; gy=470
d.polygon([(0,H),(0,gy+70),(ox,gy+50),(ox+40*s,gy+14),(ox+70*s,gy),(ox+95*s,gy),(W,gy),(W,H)],fill=(96,120,70))
rock=[(ox+70*s,gy-10*s),(ox+80*s,gy-11*s),(ox+95*s,gy-3*s),(ox+95*s,gy),(W,gy),(W,gy-36*s),(ox+150*s,gy-38*s),(ox+105*s,gy-36*s),(ox+82*s,gy-28*s),(ox+70*s,gy-17*s),(ox+66*s,gy-12*s)]
d.polygon(rock,fill=(140,128,112),outline=(80,70,60))
d.rectangle([ox+70*s,gy-2,ox+95*s,gy+4],fill=(138,122,98))
d.ellipse([ox+77*s-16,gy-12,ox+77*s+16,gy+2],fill=(40,30,25))
d.text((ox+72*s,gy+12),"fire-ring",fill=(30,20,10),font=f)
def person(x,hft,col,label):
    hp=hft*s; d.line([(x,gy),(x,gy-hp*0.6)],fill=col,width=5); d.ellipse([x-8,gy-hp-4,x+8,gy-hp+12],fill=col)
    d.text((x-30,gy-hp-36),label,fill=col,font=f)
person(ox+87*s,3.5,(90,40,30),"halfling")
person(ox+60*s,5.5,(40,40,110),"you")
fx=ox+30*s; d.rectangle([fx-6,gy-28*s,fx+6,gy+16],fill=(90,70,50)); d.ellipse([fx-80,gy-40*s,fx+80,gy-26*s],fill=(60,95,50))
d.text((fx-55,gy-26*s+8),"young fig",fill=(20,40,20),font=f)
d.text((ox+66*s,gy-11*s-34),"lip of the roof, ~10 ft",fill=(40,30,20),font=f)
d.text((ox+96*s,gy-12*s),"back wall",fill=(40,30,20),font=f)
d.text((ox+118*s,gy-30*s),"rock face, ~30 ft",fill=(40,30,20),font=f)
d.text((30,gy+80),"west, downhill: the path, tree-fern, the stream ravine below",fill=(250,245,230),font=f)
d.text((W-560,gy+80),"east, uphill: rock, then the Ridge",fill=(250,245,230),font=f)
out=Image.new('RGB',(W,top.height+H),(236,224,196)); out.paste(top,(0,0)); out.paste(side,(0,top.height))
out.save('/home/user/game-RangerMagePsion/PLAYER/maps/the-hand.jpg',quality=86)
print(out.size)
