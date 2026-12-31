import json, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont
E="/tmp/claude-0/s/077569697180/scratchpad/s2e2"; B=E+"/build"; C=E+"/caps"; D=E+"/dl"; LN=B+"/lines"; os.makedirs(LN,exist_ok=True); os.makedirs(C,exist_ok=True)
F={"sud":"sudais-A.mp3","summ":"summayya.mp3","baba":"babba.mp3","alq":"alqama-A.mp3"}
SP={"sud":"Sudais","summ":"Summayya","baba":"Babba","alq":"Alqama"}
# id: (file, start, end, [(offset, urdu, roman)])
L={1:("sud",0.00,4.45,[(0,"ہاہاہا! دیکھو، بلی ناچ رہی ہے!","Hahaha! Dekho, billi naach rahi hai!")]),
2:("summ",0.00,2.36,[(0,"سدیس! بلی کو درد ہو رہا ہے!","Sudais! Billi ko dard ho raha hai!")]),
3:("sud",4.72,7.75,[(0,"بلی تو بول بھی نہیں سکتی! اسے کیا پتا؟","Billi toh bol bhi nahi sakti! Usse kya pata?")]),
4:("alq",0.10,2.05,[(0,"سدیس، چھوڑ دو اس کو!","Sudais, chhor do usko!")]),
5:("sud",7.88,9.55,[(0,"نہیں! میری مرضی!","Nahi! Meri marzi!")]),
6:("summ",2.50,4.98,[(0,"ببا، کیا جانور کو بھی درد ہوتا ہے؟","Babba, kya janwar ko bhi dard hota hai?")]),
7:("baba",0.15,6.18,[(0,"سدیس، اگر کوئی تمہارے بال کھینچے","Sudais, agar koi tumhare baal kheenche"),(3.37,"اور تم کچھ کہہ بھی نہ سکو، تب؟","aur tum kuch keh bhi na sako… tab?")]),
8:("sud",9.75,14.20,[(0,"مجھے بہت درد ہوگا","Mujhe bohat dard hoga."),(2.97,"اور رونا آئے گا","Aur rona aayega.")]),
9:("baba",6.42,11.00,[(0,"بلی بھی وہی محسوس کرتی ہے، بیٹا","Billi bhi wahi mehsoos karti hai, beta."),(2.70,"بس بتا نہیں سکتی","Bas bata nahi sakti.")]),
10:("sud",14.38,17.08,[(0,"سوری بلی! یہ لو، دودھ","Sorry, billi! Ye lo, doodh.")]),
11:("sud",17.10,21.65,[(0,"اچھے ماموں! یہ مجھے پیار کر رہی ہے!","Achey Mamu! Ye mujhe pyaar kar rahi hai!")]),
12:("baba",11.15,14.40,[(0,"دیکھا؟ رحم کرو، تو پیار ملتا ہے","Dekha? Reham karo… toh pyaar milta hai.")]),
13:("summ",5.15,9.20,[(0,"آپ بتائیں، آپ کے بچے جانوروں سے پیار کرتے ہیں","Aap batayein — aap ke bachay janwaron se PYAAR karte hain…"),(3.33,"یا تنگ؟","ya TANG?")])}
# scenes: clip, natural, target, [(line, offset)]
S=[("v1.mp4",4.04,4.7,[(1,0.15)]),("v2.mp4",10.04,10.3,[(2,0.1),(3,2.75),(4,6.05),(5,8.25)]),("v3.mp4",4.04,4.04,[(6,0.6)]),
("v4a.mp4",10.04,11.6,[(7,0.3),(8,6.8)]),("v4b.mp4",6.04,6.04,[(9,0.3)]),("v7.mp4",5.04,5.04,[(10,0.5)]),
("v6.mp4",8.04,8.7,[(11,0.2),(12,5.1)]),("v8.mp4",7.04,7.04,[(13,0.5)])]
st=[];t=0
for s in S: st.append(t); t+=s[2]
TOTAL=t
place=[]  # (line id, abs time)
for k,s in enumerate(S):
    for lid,off in s[3]: place.append((lid,st[k]+off))
# voice lines
inp=[];fl=[]
for n,(lid,at) in enumerate(place):
    f,a,b,_=L[lid]; o=f"{LN}/{lid:02d}-{SP[f].lower()}.wav"
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",f"{D}/{F[f]}","-af",f"atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={b-a-0.06:.3f}:d=0.06,loudnorm=I=-16:TP=-1.5","-ar","44100","-ac","1",o],check=True)
    inp+=["-i",o]; ms=int(at*1000); fl.append(f"[{n}:a]adelay={ms}|{ms}[l{n}]")
fl.append("".join(f"[l{n}]" for n in range(len(place)))+f"amix=inputs={len(place)}:normalize=0:duration=longest,apad,atrim=0:{TOTAL:.3f},loudnorm=I=-14:TP=-1.5[o]")
subprocess.run(["ffmpeg","-y","-loglevel","error"]+inp+["-filter_complex",";".join(fl),"-map","[o]","-ar","44100","-ac","2",B+"/voice.wav"],check=True)
# captions
IN='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'; UR='/usr/share/fonts/truetype/noto/NotoNastaliqUrdu-Bold.ttf'
fR=ImageFont.truetype(IN,60); fU=ImageFont.truetype(UR,46,layout_engine=ImageFont.Layout.RAQM); fP=ImageFont.truetype(IN,34)
PILL={"Sudais":(70,120,230),"Summayya":(236,92,150),"Babba":(240,180,40),"Alqama":(60,150,220)}
def wrap(d,txt,f,W=960,**k):
    w=txt.split(); R=[""]
    for x in w:
        tt=(R[-1]+" "+x).strip()
        if d.textlength(tt,font=f,**k)<=W: R[-1]=tt
        else: R.append(x)
    return R
def stroke(d,xy,tx,f,fill,sw=5,**k): d.text(xy,tx,font=f,fill=fill,stroke_width=sw,stroke_fill=(0,0,0),**k)
caps=[]
for lid,at in place:
    f,a,b,parts=L[lid]
    for j,(off,u,r) in enumerate(parts):
        s0=at+off; e0=at+(parts[j+1][0] if j+1<len(parts) else (b-a)+0.5)
        caps.append([s0,e0,SP[f],u,r])
for i in range(len(caps)-1): caps[i][1]=min(caps[i][1],caps[i+1][0])
caps[-1][1]=TOTAL
out=[]
for n,(s0,e0,sp,u,r) in enumerate(caps):
    im=Image.new("RGBA",(1080,560),(0,0,0,0)); d=ImageDraw.Draw(im)
    pw=d.textlength(sp,font=fP)+44
    d.rounded_rectangle(((1080-pw)/2,0,(1080+pw)/2,54),radius=27,fill=PILL[sp]+(255,)); d.text(((1080-pw)/2+22,7),sp,font=fP,fill=(255,255,255))
    y=62
    for ln in wrap(d,u,fU,direction="rtl",language="ur"):
        w=d.textlength(ln,font=fU,direction="rtl",language="ur"); stroke(d,((1080-w)/2,y),ln,fU,(255,255,255),4,direction="rtl",language="ur"); y+=100
    y+=4
    for ln in wrap(d,r,fR):
        w=d.textlength(ln,font=fR); stroke(d,((1080-w)/2,y),ln,fR,(255,255,255),6); y+=74
    bb=im.getbbox(); assert bb[0]>=20 and bb[2]<=1060 and bb[3]<=560,(n,bb)
    im.save(f"{C}/c{n:02d}.png"); out.append((f"c{n:02d}.png",s0,e0))
im=Image.new("RGBA",(1080,300),(0,0,0,0)); d=ImageDraw.Draw(im); f1=ImageFont.truetype(IN,40); f2=ImageFont.truetype(IN,46)
tx="Summayya ke Sawal · Season 2  #2"; w=d.textlength(tx,font=f1)+60
d.rounded_rectangle(((1080-w)/2,20,(1080+w)/2,92),radius=36,fill=(236,92,150,255)); d.text(((1080-w)/2+30,32),tx,font=f1,fill=(255,255,255))
y=120
for ln in ["Sudais ne billi ki dum kheenchi…","phir Achey Mamu ne kya kaha?"]:
    w=d.textlength(ln,font=f2); stroke(d,((1080-w)/2,y),ln,f2,(255,215,60),6); y+=64
im.save(C+"/tag.png")
im=Image.new("RGBA",(1080,420),(0,0,0,0)); d=ImageDraw.Draw(im); fa=ImageFont.truetype(IN,50); fs=ImageFont.truetype(IN,32)
d.rounded_rectangle((50,10,1030,330),radius=36,fill=(25,20,40,200)); y=45
for ln,col,f in [("Jo reham nahi karta,",(255,255,255),fa),("us par reham nahi kiya jata",(255,215,60),fa),("— Sahih Bukhari (mafhoom)",(220,220,220),fs)]:
    w=d.textlength(ln,font=f); d.text(((1080-w)/2,y),ln,font=f,fill=col); y+=85
im.save(C+"/card.png")
card=(st[4]+2.9,st[5]+2.6)
# assemble
endclip=sys.argv[1]; dst=sys.argv[2]
inp=[];f=[]
for k,(v,nat,tg,_) in enumerate(S):
    inp+=["-i",f"{B}/{v}"]; fac=tg/nat
    f.append(f"[{k}:v]setpts={fac:.4f}*(PTS-STARTPTS),scale=1080:1920:flags=lanczos,setsar=1,fps=30,tpad=stop_mode=clone:stop_duration=2,trim=0:{tg:.3f},setpts=PTS-STARTPTS[s{k}]")
n=len(S); f.append("".join(f"[s{k}]" for k in range(n))+f"concat=n={n}:v=1:a=0[base]")
idx=n; ov=[]
def add(png,a,b,y):
    global idx; inp.extend(["-loop","1","-t",f"{TOTAL:.3f}","-i",f"{C}/{png}"]); ov.append((idx,a,b,y)); idx+=1
add("tag.png",0,3.8,60)
for p,a,b in out: add(p,round(a,3),round(b,3),1300)
add("card.png",round(card[0],3),round(card[1],3),170)
last="base"
for j,(i,a,b,y) in enumerate(ov):
    f.append(f"[{last}][{i}:v]overlay=0:{y}:enable='between(t,{a},{b})':shortest=1[o{j}]"); last=f"o{j}"
a0=idx; inp+=["-i",B+"/voice.wav","-i",B+"/meow.mp3","-i",B+"/purr.mp3","-i",B+"/pop.wav","-i",B+"/whoosh.wav","-i",f"{B}/{endclip}"]
def sfx(src,chain,t,vol,lab): ms=int(t*1000); f.append(f"[{src}:a]{chain}adelay={ms}|{ms},volume={vol}[{lab}]")
mw="atrim=0:0.9,asetpts=PTS-STARTPTS,afade=t=out:st=0.8:d=0.1,"; mw2="atrim=1.75:2.5,asetpts=PTS-STARTPTS,afade=t=out:st=0.65:d=0.1,"
sfx(a0+1,mw,0.55,0.55,"m0"); sfx(a0+1,mw2,2.6,0.45,"m1"); sfx(a0+1,mw,st[1]+2.4,0.35,"m2"); sfx(a0+1,mw2,st[5]+3.4,0.3,"m3")
pd=st[7]+S[7][2]-st[6]; sfx(a0+2,f"atrim=0:{pd:.2f},asetpts=PTS-STARTPTS,afade=t=in:d=1,afade=t=out:st={pd-1:.2f}:d=1,",st[6],0.35,"p0")
sfx(a0+3,"",card[0],0.7,"pp"); sfx(a0+4,"",st[2],0.45,"w0")
f.append(f"[{a0}:a][m0][m1][m2][m3][p0][pp][w0]amix=inputs=8:duration=first:normalize=0,aformat=sample_rates=44100:channel_layouts=stereo[va]")
f.append(f"[{last}]trim=0:{TOTAL:.3f},setpts=PTS-STARTPTS,format=yuv420p[mv]")
e=a0+5; f.append(f"[{e}:v]scale=1080:1920,setsar=1,fps=30,format=yuv420p[ev];[{e}:a]aformat=sample_rates=44100:channel_layouts=stereo[ea]")
f.append("[mv][va][ev][ea]concat=n=2:v=1:a=1[V][A]")
subprocess.run(["ffmpeg","-y","-loglevel","error"]+inp+["-filter_complex",";".join(f),"-map","[V]","-map","[A]","-c:v","libx264","-preset","medium","-crf","19","-c:a","aac","-b:a","192k","-movflags","+faststart",dst],check=True)
json.dump(dict(start=st,total=TOTAL,caps=out,card=card,place=place),open(B+"/meta.json","w"),indent=1)
print("done",dst,TOTAL)
