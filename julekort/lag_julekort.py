import qrcode, random
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.pagesizes import A4, A6
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
F='fonts/'  # RubikDirt.ttf, ArchivoBlack.ttf, Archivo.ttf, ArchivoBold.ttf fra Google Fonts
for n,f in [('Dirt','RubikDirt.ttf'),('Black','ArchivoBlack.ttf'),('Arch','Archivo.ttf'),('ArchB','ArchivoBold.ttf')]:
    pdfmetrics.registerFont(TTFont(n,F+f))
RED=(0.784,0.063,0.18);DEEP=(0.43,0.03,0.09);BLK=(0.082,0.063,0.07);SNOW=(0.965,0.945,0.906);PIN=(0.765,0.78,0.80)
BASE='https://fredrickandrenygard-cmd.github.io/julegrums-cupen/'
FOLK=[
 ('natalie','Natalie','Du er 17 og har sett alt. Men du har aldri hørt deg selv skrike om pinnekjøtt. I kveld skjer det.'),
 ('jim','Jim','Du har overlevd mange juler med denne familien. Denne blir verre. Mye verre. Og høyere.'),
 ('anita','Anita','Du har laget jul for oss i årevis. I kveld får du lage noe annet: støy.'),
]
W,H=A6
def col(c,rgb):c.setFillColorRGB(*rgb)
def ransom(c,text,x,y,size,center=True):
    pal=[(SNOW,BLK,'Black',-4),(BLK,SNOW,'Black',3),(SNOW,RED,'Dirt',2),(DEEP,SNOW,'Black',-2),(PIN,BLK,'Black',5)]
    pad=size*0.12;ws=[]
    for i,ch in enumerate(text):
        if ch==' ':ws.append(size*0.35);continue
        f=pal[(i*3)%5][2];ws.append(pdfmetrics.stringWidth(ch,f,size)+2*pad+size*0.04)
    tot=sum(ws);cx=x-tot/2 if center else x;k=0
    for ch,w in zip(text,ws):
        if ch!=' ':
            bg,fg,f,r=pal[(k*3)%5];k+=1
            c.saveState();c.translate(cx+w/2,y+size*0.35);c.rotate(r)
            col(c,bg);c.rect(-w/2+size*0.02,-size*0.55,w-size*0.04,size*1.12,stroke=0,fill=1)
            col(c,fg);c.setFont(f,size);c.drawCentredString(0,-size*0.36,ch);c.restoreState()
        cx+=w
def pin(c,x,y,s=1,rot=-28):
    c.saveState();c.translate(x,y);c.rotate(rot);c.scale(s,s);c.setLineCap(1)
    c.setStrokeColorRGB(0.55,0.57,0.6);c.setLineWidth(1.6)
    p=c.beginPath();p.moveTo(0,0);p.lineTo(34,0);p.arcTo(30,-7,38,0,90,180);p.lineTo(4,-7)
    c.drawPath(p,stroke=1,fill=0)
    c.setStrokeColorRGB(*PIN);c.setLineWidth(1.3);c.circle(1,-3.5,3.5,stroke=1,fill=0)
    col(c,(0.6,0.63,0.66));c.setStrokeColorRGB(0.43,0.45,0.48);c.setLineWidth(.6);c.roundRect(30,-9.5,8,11,2,stroke=1,fill=1)
    c.restoreState()
def qr(c,url,x,y,size):
    q=qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M,border=0,mask_pattern={'natalie':3,'jim':1,'anita':1}[url.split('#')[1]]);q.add_data(url);q.make(fit=True)
    m=q.get_matrix();n=len(m);u=size/n;col(c,BLK)
    for r,row in enumerate(m):
        for k,v in enumerate(row):
            if v:c.rect(x+k*u,y+size-(r+1)*u,u+0.05,u+0.05,stroke=0,fill=1)
def card(c,ox,oy,slug,name,msg):
    c.saveState();c.translate(ox,oy)
    col(c,RED);c.rect(0,0,W,H,stroke=0,fill=1)
    ransom(c,'GOD JUL',W/2,H-24*mm,15)
    col(c,SNOW);c.setFont('Dirt',30);c.drawCentredString(W/2,H-42*mm,name)
    c.setFont('Arch',9.2);lines=simpleSplit(msg,'Arch',9.2,W-22*mm);yy=H-50*mm
    for l in lines:c.drawCentredString(W/2,yy,l);yy-=12
    s=46*mm;qx=(W-s)/2;qy=30*mm
    col(c,BLK);c.rect(qx-4*mm+2.2*mm,qy-4*mm-2.2*mm,s+8*mm,s+8*mm,stroke=0,fill=1)
    c.setFillColorRGB(1,1,1);c.rect(qx-4*mm,qy-4*mm,s+8*mm,s+8*mm,stroke=0,fill=1)
    qr(c,BASE+'#'+slug,qx,qy,s)
    pin(c,qx+s-6*mm,qy+s+6*mm,1.15,-20)
    col(c,SNOW);c.setFont('ArchB',8.6);c.drawCentredString(W/2,qy-9.5*mm,'Skann når dommeren sier fra.')
    c.setFont('Arch',8);c.drawCentredString(W/2,qy-13.5*mm,'Ta med mobilen. La verdigheten ligge.')
    col(c,BLK);c.rect(0,0,W,11*mm,stroke=0,fill=1)
    col(c,SNOW);c.setFont('Black',8.5);c.drawString(7*mm,4*mm,'JULEGRUMS-CUPEN 2026')
    c.setFont('Arch',8.5);c.drawRightString(W-7*mm,4*mm,'– Dommeren')
    c.restoreState()
def rules(c,ox,oy):
    c.saveState();c.translate(ox,oy)
    col(c,BLK);c.rect(0,0,W,H,stroke=0,fill=1)
    ransom(c,'REGLENE',W/2,H-24*mm,14)
    rows=[('3','deltakere'),('2','runder'),('1','straff')];y=H-52*mm
    for big,lab in rows:
        col(c,RED);c.setFont('Black',40);c.drawRightString(W/2-2*mm,y,big)
        col(c,SNOW);c.setFont('Dirt',20);c.drawString(W/2+3*mm,y+3,lab);y-=17*mm
    c.setFont('Arch',9.2);col(c,SNOW);yy=y-2*mm
    for l in simpleSplit('Vinneren av hver runde er trygg. Den som står igjen til slutt, snurrer straffehjulet. Dommerens ord er lov. Klaging gir minuspoeng.','Arch',9.2,W-22*mm):
        c.drawCentredString(W/2,yy,l);yy-=12.5
    col(c,RED);c.rect(0,0,W,11*mm,stroke=0,fill=1)
    col(c,SNOW);c.setFont('Black',8.5);c.drawCentredString(W/2,4*mm,'JULEGRUMS-CUPEN 2026')
    c.restoreState()
def crop(c,x,y):
    c.setStrokeColorRGB(.5,.5,.5);c.setLineWidth(.4);L=4*mm;g=1.5*mm
    for dx in(0,W):
        for dy in(0,H):
            X,Y=x+dx,y+dy;sx=-1 if dx==0 else 1;sy=-1 if dy==0 else 1
            c.line(X+sx*g,Y,X+sx*(g+L),Y);c.line(X,Y+sy*g,X,Y+sy*(g+L))
out='./'
# A6
c=canvas.Canvas(out+'julekort-A6.pdf',pagesize=A6);c.setTitle('Julegrums-cupen 2026 – julekort')
for s,n,m in FOLK:card(c,0,0,s,n,m);c.showPage()
rules(c,0,0);c.showPage();c.save()
# A4 landscape, 2 per page
from reportlab.lib.pagesizes import landscape
PW,PH=landscape(A4)
c=canvas.Canvas(out+'julekort-A4.pdf',pagesize=(PW,PH));c.setTitle('Julegrums-cupen 2026 – utskriftsark')
items=[('c',*f) for f in FOLK]+[('r',)]
gap=8*mm;mx=(PW-2*W-gap)/2;my=(PH-H)/2
for i in range(0,4,2):
    for j,it in enumerate(items[i:i+2]):
        x=mx+j*(W+gap)
        if it[0]=='c':card(c,x,my,*it[1:])
        else:rules(c,x,my)
        crop(c,x,my)
    c.setFont('Arch',8);c.setFillColorRGB(.4,.4,.4);c.drawCentredString(PW/2,my-10*mm,'Skriv ut i faktisk størrelse / 100 % (ikke «tilpass til side»). Klipp langs merkene. A6, passer i C6-konvolutt.')
    c.showPage()
c.save()
