"""The choice sheet for the turtle's head, and its film: A the head keeps its size, B as today."""
import sys,os,json,subprocess; sys.path.insert(0,'.')
import turtle_clips as T
from PIL import Image,ImageDraw,ImageFont
F=lambda n,b=False: ImageFont.truetype('C:/Windows/Fonts/segoeui%s.ttf'%('b' if b else ''),n)
BG,INK,DIM=(39,33,48),(240,236,246),(168,158,184)
SEQ=[('tuck_in',1),('peek_slow',2)]
def frame(way,c,k):
    if way=='A':
        r=json.load(open(f'out/turtle/frames/_rec/{c}/{k:03d}.json')); return Image.open(f'out/turtle/frames/common/{c}/x3/{k:03d}.png').convert('RGBA'),r['box'],r['px']
    b=json.load(open(f'out/turtle/film/old/{c}/x3/{k:03d}.json')); return Image.open(f'out/turtle/film/old/{c}/x3/{k:03d}.png').convert('RGBA'),b,None
px=frame('A','tuck_in',0)[2]; s=px*3
def put(way,c,k,scale,W=170,up=170,low=24):
    """the picture with its middle and its floor always in the same place; scale 3 = as drawn, 1 = real size"""
    im,b,_=frame(way,c,k); C=Image.new('RGBA',(int(2*W*s),int((up+low)*s))); C.paste(im,(round(W*s+b[0]*s),round(up*s-b[3]*s)),im)
    return C if scale==3 else C.resize((round(C.width*scale/3),round(C.height*scale/3)),Image.LANCZOS)
def old_has(c,k): return os.path.exists(f'out/turtle/film/old/{c}/x3/{k:03d}.json')
if sys.argv[1]=='sheet':
    picks=[('peek_slow',int(k)) for k in sys.argv[2].split(',')]
    ims={w:[put(w,*p,3) for p in picks] for w in 'AB'}; small={w:[put(w,*p,1) for p in picks] for w in 'AB'}
    cw,ch=ims['A'][0].size; sw,sh=small['A'][0].size; M=30; H=70+2*(56+ch+sh+24)
    P=Image.new('RGB',(2*M+cw*len(picks),H),BG); d=ImageDraw.Draw(P); y=18
    d.text((M,y),'How should the turtle\'s head come out of its shell?',font=F(26,True),fill=INK); y=70
    for w,t in (('A','A   The head keeps its size. The doorway is bigger, so the shell hides less of it'),('B','B   As now: the shell hides more of it. The head shrinks to fit the doorway')):
        d.text((M,y),t,font=F(21,True),fill=INK); y+=40
        for i in range(len(picks)): P.paste(ims[w][i],(M+cw*i,y),ims[w][i])
        y+=ch
        for i in range(len(picks)): P.paste(small[w][i],(M+cw*i+(cw-sw)//2,y),small[w][i])
        d.text((M,y+4),'real size',font=F(15),fill=DIM); y+=sh+40
    P.crop((0,0,P.width,y)).save(sys.argv[3]); print(P.width,y)
else:
    fr=[]
    for c,step in SEQ:
        C=T.CLIPS[c]; ks=[k for k in range(C.n) if old_has(c,k)]
        for i,k in enumerate(ks):
            e=C.at[ks[i+1]] if i+1<len(ks) else C.end+1
            fr+= [(c,k)]*max(1,round((e-C.at[k])*30/60)) if False else [(c,k,e-C.at[k])]
    tick=T.K.TICK if hasattr(T,'K') and hasattr(T.K,'TICK') else 30
    import kit_out as O; tick=O.TICK
    seq=[]
    for c,k,n in fr: seq+=[(c,k)]*max(1,round(n*30/tick))
    first,last=seq[0],seq[-1]; hold=[first]*20; mid=[q for q in seq if q[0]=='tuck_in']; seq=hold+mid+[mid[-1]]*24+[q for q in seq if q[0]=='peek_slow']+[last]*36
    A=put('A',*first,3); a=put('A',*first,1); W,H=2*A.width+40,A.height+a.height+90; W+=W%2; H+=H%2
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','16','-pix_fmt','yuv420p',sys.argv[2]],stdin=subprocess.PIPE)
    cache={}
    for q in seq:
        if q not in cache:
            P=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(P)
            for i,(w,t) in enumerate((('A','A   head keeps its size'),('B','B   as now, head shrinks'))):
                x=i*(A.width+40); d.text((x+20,14),t,font=F(22,True),fill=INK); b,c2=put(w,*q,3),put(w,*q,1); P.paste(b,(x,50),b); P.paste(c2,(x+(b.width-c2.width)//2,60+b.height),c2)
            cache={q:P.tobytes()}
        p.stdin.write(cache[q])
    p.stdin.close(); print(p.wait(),len(seq)/30,'s',W,H)
