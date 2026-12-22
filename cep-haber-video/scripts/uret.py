#!/usr/bin/env python3
"""Konusan cep telefonu karakterli 3B haber videosu kurucu.
python3 uret.py video.json kare   -> kareler.jpg (kontrol) + sure
python3 uret.py video.json video  -> <dosya>.mp4 ve YouTube yuklemesi icin <dosya> yukle.mp4 (3.6 MB alti)"""
import os,sys,json,wave,subprocess,shutil,base64,glob,time
HERE=os.path.dirname(os.path.abspath(__file__));AS=os.path.join(HERE,"..","assets");IS=os.path.abspath("_cep_calisma");os.makedirs(IS,exist_ok=True)
def kur():
    for m,p in(("numpy","numpy"),("cv2","opencv-python-headless"),("supertonic","supertonic"),("playwright","playwright"),("PIL","pillow")):
        try:__import__(m)
        except ImportError:subprocess.run([sys.executable,"-m","pip","install","-q","--break-system-packages",p],check=True)
kur()
import numpy as np,cv2
MK=json.load(open('marka.json' if os.path.exists('marka.json') else os.path.join(AS,'marka.json')));W,H=1080,1920;SR=48000
TIP=dict(giris=["konu"],firlat=["buyuk"],dusen=["buyuk"],altin=["buyuk"],parmak=["buyuk"],kule=["a","b","a_yazi","b_yazi","b_ad"],fark=["buyuk"],sisme=["ilk","buyuk"],carpan=["buyuk"],sakin=["buyuk"],soru=["buyuk"],kapanis=[])
TR=lambda s:s.replace("i","İ").replace("ı","I").upper()
def oku(f):
    J=json.load(open(f));S=J["sahneler"];assert S[0]["tip"]=="giris" and S[-1]["tip"]=="kapanis","ilk sahne giris, son sahne kapanis olmali"
    for n,q in enumerate(S):
        assert q["tip"] in TIP,f"sahne {n}: bilinmeyen tip {q['tip']}"
        for k in TIP[q["tip"]]:assert k in q,f"sahne {n} ({q['tip']}): {k} eksik"
        assert 1<=len(q["ses"])<=2,f"sahne {n}: ses 1-2 cumle olmali"
        for k in("ust","buyuk","ilk","b_ad","a_ad","a_yazi","b_yazi","konu"):
            if k in q:q[k]=TR(q[k])
        if q["tip"]=="giris":
            w=q["konu"].split()
            if len(q["konu"])<=9 or len(w)==1:q["satirlar"]=[q["konu"]]
            else:
                j=min(range(1,len(w)),key=lambda i:abs(len(" ".join(w[:i]))-len(" ".join(w[i:]))));q["satirlar"]=[" ".join(w[:j])," ".join(w[j:])]
        if q["tip"]=="fark":assert S[n-1]["tip"]=="kule",f"sahne {n}: fark, kule sahnesinden hemen sonra gelmeli"
        if q["tip"]=="sisme":assert len(q["ses"])==2,f"sahne {n}: sisme iki cumle ister"
    return J
def seslendir(J):
    import supertonic
    V=[];bas=[];sure=[];ikinci=[];pos=0;tt=supertonic.TTS();st=tt.get_voice_style("M1");M=[q["ses"] for q in J["sahneler"]];son=len(M)-1
    for i,sc in enumerate(M):
        P=[];n0=int([.42,.05][min(i,1)]*SR) if i<son else int(.5*SR);P.append(np.zeros(n0));ik=None
        for k,x in enumerate(sc):
            a=np.asarray(tt.synthesize(x,voice_style=st,lang="tr",speed=1.05,total_steps=20)[0]).squeeze();ix=np.where(abs(a)>.012)[0];a=a[max(0,ix[0]-400):ix[-1]+1800];a=a*.13/np.sqrt(np.mean(a**2))
            p=subprocess.run(f"ffmpeg -loglevel error -f f32le -ar {tt.sample_rate} -ac 1 -i - -af rubberband=pitch=1.22:tempo=1.04:formant=shifted,highpass=f=100,equalizer=f=3000:t=q:w=1:g=2,acompressor=threshold=-20dB:ratio=3:attack=5:release=80:makeup=2,aecho=0.9:0.5:23|41:0.10|0.06 -ar 48000 -f f32le -".split(),input=np.clip(a,-1,1).astype("<f4").tobytes(),capture_output=True,check=True);y=np.frombuffer(p.stdout,"<f4")
            if k==1:ik=sum(map(len,P))/SR
            P+=[y,np.zeros(int(.12*SR))]
        y=np.concatenate(P+[np.zeros(int((.10 if i<son else .7)*SR))]);n=int(np.ceil(len(y)/SR*30))*SR//30;y=np.concatenate([y,np.zeros(n-len(y))]);bas.append(pos/SR);sure.append(n/SR);ikinci.append(ik or 0);V.append(y);pos+=n
    v=np.concatenate(V);v=v/abs(v).max()*.9;N=round(len(v)/SR*30)
    en=np.convolve(abs(v),np.ones(1500)/1500,"same");en=np.clip(en/np.percentile(en,96),0,1)
    D=dict(ikinci=ikinci,bas=bas,sure=sure,env=[round(float(en[min(int(k/30*SR)+500,len(en)-1)]),3) for k in range(N)],N=N,ses=M);efekt(J,D,v,bas,sure,ikinci);json.dump(D,open(IS+"/zaman.json","w"));return D
def efekt(J,D,v,b,s,ik):
    r=np.random.default_rng(2);m=np.zeros(len(v)+3*SR);ti=lambda s:np.arange(int(s*SR))/SR
    def add(x,t,g=1):
        i=int(max(0,t)*SR);x=x[:max(0,len(m)-i)];m[i:i+len(x)]+=x*g
    lp=lambda x,k:np.convolve(x,np.ones(k)/k,"same")
    def boom(g=1,s=1.2):q=ti(s);return g*(np.sin(2*np.pi*(38*q+14*(1-np.exp(-q*14))))*np.exp(-q*3.6)+lp(r.normal(size=len(q)),60)*np.exp(-q*14)*2)
    def vis(s=.35):q=ti(s);x=r.normal(size=len(q));e=np.sin(np.pi*q/s)**2;return (lp(x,14)-lp(x,90))*e*1.6
    def sang(f=2100,s=.5):q=ti(s);return (np.sin(2*np.pi*f*q)+.6*np.sin(2*np.pi*f*1.51*q)+.3*np.sin(2*np.pi*f*2.76*q))*np.exp(-q*11)
    def pop():q=ti(.16);return np.sin(2*np.pi*(260*q+900*q*q*4))*np.exp(-q*22)
    # muzik: karanlik pad + nabiz + davul
    AK=[[55,82.4,130.8,164.8],[43.65,87.3,130.8,174.6],[49,73.4,123.5,146.8],[55,82.4,130.8,196]];bl=2.4
    for k in range(int(len(v)/SR/bl)+1):
        q=ti(bl+.8);e=np.minimum(1,q/.5)*np.minimum(1,(bl+.8-q)/.8);x=sum(((f*dd*q)%1-.5) for f in AK[k%4] for dd in(1,1.006,.995));add(lp(lp(x,70),50)*e,k*bl,.030)
        for h in range(8):z=ti(.2);f=AK[k%4][0]*2;add(lp(((f*z)%1-.5),24)*np.exp(-z*15),k*bl+h*.3,.16)
        for h,g in((0,.42),(.9,.22),(1.2,.36),(2.1,.2)):add(boom(1,.55),k*bl+h,g*.6)
        for h in range(4):z=ti(.05);add(np.diff(r.normal(size=len(z)+1))*np.exp(-z*90),k*bl+.3+h*.6,.02)
    m[:len(v)]*=1-.42*np.clip(np.convolve(abs(v),np.ones(4800)/4800,"same")/.1,0,1)
    add(vis(.4),0,.4)
    for i,q in enumerate(J["sahneler"]):
        t,d,p=b[i],s[i],q["tip"]
        if i:add(vis(),t-.17,.30 if p!="sakin" else .12)
        if p=="giris":add(boom(),t+.36,.85);add(pop(),t+d*.56,.5)
        if p=="firlat":
            add(boom(1,.8),t+d*.31,1.0);add(pop(),t+d*.31,.6)
            if q.get("para",True):
                for j in range(9):add(sang(1900+90*(j*5%7),.4),t+d*.31+.35+j*.09,.05)
        if p=="dusen":z=t+(ik[i]+.55 if ik[i] else .9);add(boom(),z,1.05);add(pop(),z+.62,.6)
        if p=="altin":
            for j in range(int((d-.9)/.11)):add(sang(1800+110*(j*3%8),.35),t+.6+j*.11,.042)
            add(pop(),t+d*.5,.5)
        if p=="parmak":add(sang(2500,1.2),t+d*.45,.20);add(boom(1,.6),t+d*.45,.5)
        if p=="kule":add(lp(r.normal(size=int(.9*SR)),200)*np.sin(np.pi*ti(.9)/.9),t+.1,2.2);add(boom(1,.6),t+.85,.7)
        if p=="fark":
            for j in range(3):add(pop(),t+j*.62,.22)
            add(boom(1,.7),t+d*.3,.7)
        if p=="sisme":z=t+ik[i]+(d-ik[i])*.52;add(pop(),t+ik[i]+.05,.4);add(boom(1,.9),z,1.0);add(pop(),z,.6);[add(sang(1900+90*(j*5%7),.4),z+.3+j*.09,.045) for j in range(8)]
        if p=="carpan":add(boom(),t+.42,1.1)
        if p=="sakin":add(boom(.6,1.8),t+.5,.5)
        if p=="soru":add(pop(),t+.12,.5)
        if p=="kapanis":add(boom(1,1.6),t+.18,.95);add(sang(1568,1.6),t+.2,.10);add(sang(2093,1.6),t+.34,.09)
    m=m[:len(v)];m[-SR//2:]*=np.linspace(1,0,SR//2);x=np.tanh(v*.95+m*.62);x=x/abs(x).max()*.94
    w=wave.open(IS+"/mix.wav","wb");w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype("<i2").tobytes());w.close()
yy,xx=np.mgrid[0:H,0:W].astype("f4");v=1-.50*np.clip((((xx-W/2)/(W*.78))**2+((yy-H*.47)/(H*.66))**2)-.22,0,1);VG=cv2.merge([(v*255).astype("u1")]*3);rng=np.random.default_rng(4);GR=cv2.resize(rng.integers(0,8,(H//2,W//2),dtype="u1"),(W,H));GR=cv2.merge([GR]*3)
x=np.arange(256)/255;S=x*x*(3-2*x);LB=np.clip((.75*x+.25*S)*.965+.028,0,1);LG=np.clip(.72*x+.28*S,0,1);LR=np.clip((.70*x+.30*S)*1.03,0,1);LUT=(np.stack([LB,LG,LR],1)*255).astype("u1").reshape(1,256,3)
def logo():
    """marka.json'da logo varsa onu kullanir, yoksa kanal adindan tabela cizer"""
    if MK.get("logo"):assert os.path.exists(MK["logo"]),"logo bulunamadi: "+MK["logo"];return MK["logo"]
    from PIL import Image,ImageDraw,ImageFont
    o=IS+"/logo.png";w=TR(MK["kanal"]).split();j=max(1,(len(w)+1)//2);L=[" ".join(w[:j])]+([" ".join(w[j:])] if w[j:] else []);im=Image.new("RGBA",(1000,1000),(0,0,0,0));d=ImageDraw.Draw(im);n=len(L);h=320;y=500-h*n//2
    for i,t in enumerate(L):
        z=215
        while ImageFont.truetype(AS+"/Anton-Regular.ttf",z).getlength(t)>840:z-=4
        f=ImageFont.truetype(AS+"/Anton-Regular.ttf",z);alt=i==n-1;d.rectangle((30,y,970,y+h),fill=MK["renk"] if alt else "#f7f3ea");d.text((500,y+h*.54),t,font=f,anchor="mm",fill="#ffffff" if alt else "#111113");y+=h
    im.save(o);return o
def notu(D):
    from PIL import Image,ImageDraw,ImageFont
    i=Image.new("RGB",(W,H));d=ImageDraw.Draw(i);f=ImageFont.truetype(AS+"/Anton-Regular.ttf",30);s="Ses ve animasyon yapay zekâ ile üretildi.";d.text(((W-d.textlength(s,font=f))/2,1785),s,font=f,fill=(185,200,205));return int((D["bas"][-1]+1)*30),np.asarray(i)[...,::-1].astype("f4")
def son(im,n,NB,NOT):
    k=cv2.resize(im,(W//4,H//4),interpolation=cv2.INTER_AREA);k=cv2.subtract(k,(150,150,150,0));k=cv2.add(cv2.GaussianBlur(k,(0,0),6),cv2.GaussianBlur(k,(0,0),24));im=cv2.addWeighted(im,1,cv2.resize(k,(W,H)),.60,0);im=cv2.LUT(im,LUT);g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY);im=cv2.addWeighted(im,1.18,cv2.merge([g,g,g]),-.18,0);im=cv2.multiply(im,VG,scale=1/255);im=cv2.subtract(im,GR)
    if n>=NB:
        a=min(1,(n-NB)/8);im=cv2.add(im,(NOT*a).astype('u1'))
    return im
def krom():
    for a in("/usr/bin/google-chrome","/usr/bin/chromium",*glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome"),*glob.glob(os.path.expanduser("~/.cache/ms-playwright/chromium-*/chrome-linux*/chrome"))):
        if os.path.exists(a):return a
    subprocess.run([sys.executable,"-m","playwright","install","chromium"],check=True);return glob.glob(os.path.expanduser("~/.cache/ms-playwright/chromium-*/chrome-linux*/chrome"))[0]
class Cekim:
    def __init__(s,D):
        from playwright.sync_api import sync_playwright
        s.p=sync_playwright().start();s.b=s.p.chromium.launch(executable_path=krom(),args=["--no-sandbox","--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"]);g=s.g=s.b.new_page();g.on("pageerror",lambda e:print("HATA",e))
        g.set_content("<canvas></canvas>");g.evaluate("([f,l,m])=>{window.FONT=f;window.LOGO='data:image/png;base64,'+l;window.MARKA=m}",[*[base64.b64encode(open(q,"rb").read()).decode() for q in(AS+"/Anton-Regular.ttf",logo())],MK]);g.add_script_tag(path=AS+"/film.b.js");g.evaluate("d=>basla(1080,1920,d)",D);s.nt=notu(D)
    def al(s,n):return son(cv2.imdecode(np.frombuffer(base64.b64decode(s.g.evaluate(f"kare({n})").split(",")[1]),"u1"),1),n,*s.nt)
    def kapat(s):s.b.close();s.p.stop()
if __name__=="__main__":
    J=oku(sys.argv[1]);mod=sys.argv[2];Z=IS+"/zaman.json";D=json.load(open(Z)) if os.path.exists(Z) else None
    if mod=="parca":
        D["sahneler"]=J["sahneler"];a,b,o=int(sys.argv[3]),int(sys.argv[4]),sys.argv[5];c=Cekim(D);q=subprocess.Popen(f"ffmpeg -y -loglevel error -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p -threads 1 {o}".split(),stdin=subprocess.PIPE)
        for n in range(a,b):q.stdin.write(c.al(n).tobytes())
        q.stdin.close();assert q.wait()==0;c.kapat();sys.exit()
    if not D or D["ses"]!=[q["ses"] for q in J["sahneler"]]:D=seslendir(J)
    N=D["N"];print(f"sure {N/30:.1f} sn"+("  UYARI: 58 sn uzerinde, metni kisalt" if N/30>58 else ""));D["sahneler"]=J["sahneler"]
    if mod=="kare":
        c=Cekim(D);k=len(D["bas"]);S=np.zeros((3*480,k*270,3),"u1")
        for i in range(k):
            for r_,f in enumerate((.25,.6,.9)):S[r_*480:r_*480+480,i*270:i*270+270]=cv2.resize(c.al(int((D["bas"][i]+D["sure"][i]*f)*30)),(270,480),interpolation=cv2.INTER_AREA)
        cv2.imwrite("kareler.jpg",S,[1,90]);c.kapat();print("kareler.jpg")
    else:
        n=max(2,min(4,os.cpu_count() or 2));K=[N*i//n for i in range(n+1)];P=[subprocess.Popen([sys.executable,os.path.abspath(__file__),sys.argv[1],"parca",str(K[i]),str(K[i+1]),f"{IS}/p{i}.mp4"]) for i in range(n)];assert not any([p.wait() for p in P]),"cizim basarisiz"
        open(IS+"/l.txt","w").write("".join(f"file p{i}.mp4\n" for i in range(n)));F=J["dosya"]+".mp4";Y=J["dosya"]+" yukle.mp4"
        subprocess.run(["ffmpeg","-y","-loglevel","error","-f","concat","-i",IS+"/l.txt","-i",IS+"/mix.wav","-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","192k","-ac","2","-af","loudnorm=I=-14:TP=-1.5","-ar","48000","-movflags","+faststart",F],check=True)
        kb=int(3.55*8*1000*1000/(N/30)/1000)-72
        subprocess.run(["ffmpeg","-y","-loglevel","error","-i",F,"-c:v","libx265","-preset","medium","-b:v",f"{kb}k","-maxrate",f"{kb*2}k","-bufsize",f"{kb*4}k","-tag:v","hvc1","-x265-params","log-level=error","-c:a","aac","-b:a","64k","-movflags","+faststart",Y],check=True)
        print(F,round(os.path.getsize(F)/1e6,1),"MB |",Y,round(os.path.getsize(Y)/1e6,2),"MB")
