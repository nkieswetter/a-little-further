"""Private lettering for the silent picture. A separate, editable layer.
Only titles are composited here. Each clean ASHEN original is retained.
Blend directly in limited Rec.709 channel codes to avoid an RGB roundtrip.
A cache of coverage maps is NOT used for authoring. Change a cue and use
a new edition label. Input and output dependencies are in the receipts.
"""
from PIL import Image,ImageFont,ImageDraw,ImageFilter
import numpy as np,sys,hashlib
from pathlib import Path
from inscriptionD import date_paths
from proofread import read,write,sha
from conform import ff,media,movie_data,sp
from joins import parse
from study import frames,sheet
W,H=1920,1080
HIGH=5
regular='BASKVILL.TTF'
typefaces={'plain':regular,'title':regular}
CUES={
 'Seventeen':dict(start=2542,stop=2619,lines=['17 December 1903'],left=164,y=877,size=56,ink='hand',fade=[2545,2553,2610,2618]),
 'Twelve':dict(start=3869,stop=3964,lines=['12 seconds.    120 feet.'],left=157,y=876,size=77,ink='plain',space=.66,fade=[3868,3876,3955,3964]),
 'Field':dict(start=4646,stop=4778,lines=['Wright Brothers Field','Mars · 19 April 2021'],left=157,y=809,size=73,ink='plain',space=.32,leading=85,fade=[4645,4655,4767,4778]),
 'Piece':dict(start=4778,stop=4967,lines=['Ingenuity carried a piece of cloth','from the Wright Flyer’s lower left wing.'],left=None,y=866,size=70,ink='plain',space=.24,leading=82,fade=[4777,4787,4953,4966]),
 'Title':dict(start=4967,stop=5124,lines=['A Little Further'],left=None,y=535,size=134,ink='title',space=4.6,fade=[4966,4967,5050,5123])}
def fade(t,a,b,c,d):
    u=min(1.,max(.0,(t-a)/(b-a)),max(.0,(d-t)/(d-c)))
    return u*u*(3.-2.*u)
def date(k):
    # Same basis, cap, slant, pressure, lead-in and letter variations as
    # the date on the R01 drawing. The new numeral shares its pen.
    paths=list(date_paths(text=k['lines'][0]))
    extent=np.concatenate(paths)
    low,high=extent.min(0),extent.max(0)
    ratio=k['size']/28.32
    s=HIGH
    im=Image.new('L',tuple(np.ceil(((high-low)*ratio+22.)*s).astype(int)))
    draw=ImageDraw.Draw(im)
    rng=np.random.default_rng(14121903)
    for path in paths:
        q=((path-[low[0],high[1]])*[1.,-1.]*ratio+11.)*s
        u=np.gradient(path,axis=0)
        direction=(.81*u[:,1]-.59*u[:,0])/np.maximum(.001,np.linalg.norm(u,axis=1))
        stroke=(1.936+1.117*direction**2+.212*np.sin(path[:,0]*.44)+.09*rng.normal(size=len(q)))*s*ratio
        for j,(a,b) in enumerate(zip(q,q[1:])):
            pressure=int(rng.integers(235,254))
            draw.line((tuple(a),tuple(b)),pressure,width=round(stroke[j]),joint='curve')
            x,y=a;r=stroke[j]*.481
            draw.ellipse((x-r,y-r,x+r,y+r),fill=pressure+2)
    return im.crop(im.getbbox())
def typeset(k,line):
    s=HIGH
    font=ImageFont.truetype(typefaces[k['ink']],k['size']*s)
    im=Image.new('L',(W*s,round(k['size']*1.96*s)))
    draw=ImageDraw.Draw(im)
    thick=round(s*(.52 if k['ink']=='plain' else .28))
    for j,c in enumerate(line):
        x=11*s+font.getlength(line[:j+1])-font.getlength(c)+j*s*k.get('space',0.)
        assert x+font.getlength(c)<W*s
        y=int(k['size']*s*1.262)
        if c=='·':
            # This local Baskerville's U+00B7 is the missing-glyph box.
            # Draw the centre dot at 5x, centred on the lowercase bowl.
            l,t,r,b=font.getbbox('o',anchor='ls')
            cx=x+.5*font.getlength(c)
            cy=y+.5*(t+b)
            radius=.068*k['size']*s+thick*.5
            draw.ellipse((cx-radius,cy-radius,cx+radius,cy+radius),fill=255)
            continue
        draw.text((x,y),c,font=font,fill=255,anchor='ls',stroke_width=thick,stroke_fill=255)
    return im.crop(im.getbbox())
def masks(k):
    cov=Image.new('L',(W,H));baselines=[]
    for j,s in enumerate(k['lines']):
        block=date(k) if k['ink']=='hand' else typeset(k,s)
        im=block.resize((round(block.width/HIGH),round(block.height/HIGH)),Image.Resampling.LANCZOS)
        x=k['left'] if k['left'] is not None else (W-im.width)//2
        y=int(k['y']+j*k.get('leading',0)-im.height*.5)
        assert x>=120 and y>=80 and x+im.width<=1800 and y+im.height<=1000,(s,x,y,im.size)
        cov.paste(im,(x,y))
        baselines.append([x,y,x+im.width,y+im.height])
    alpha=np.array(cov,'f4')/255.
    key=np.zeros_like(alpha)
    if k['ink']!='title':
        soft=np.array(cov.filter(ImageFilter.GaussianBlur(3.3)),'f4')/255.
        halo=np.array(cov.filter(ImageFilter.GaussianBlur(12)),'f4')/255.
        key=np.clip(.697*np.roll(soft,2,axis=0)+.731*halo,.0,.718)
    return alpha,key,baselines
def prep(k):
    alpha,key,at=masks(k)
    x,y,w,h=Image.fromarray(((alpha+key)>.0001).astype('uint8')).getbbox()
    x-=x%2;y-=y%2;w+=w%2;h+=h%2
    a=alpha[y:h,x:w]
    q=key[y:h,x:w]
    def sub(a):return a.reshape(len(a)//2,2,a.shape[1]//2,2).mean(axis=(1,3))
    return (x,y,w,h),(a,sub(a)),(q,sub(q)),at
def overlay(raw,cover,v):
    (x,y,w,h),a,k,at=cover
    Y=raw[:W*H].reshape(H,W)[y:h,x:w]
    UV=raw[W*H:].reshape(2,H//2,W//2)[:,y//2:h//2,x//2:w//2]
    for i,(dest,tint,black) in enumerate(zip([Y,*UV],[222,117,132],[16,128,128])):
        alpha=a[min(1,i)]*v
        key=k[min(1,i)]*v
        plane=dest+(black-dest.astype('f4'))*key
        dest[:]=np.rint(plane+(tint-plane)*alpha).astype('u1')
    return raw
def look(tag,label,source,times=None):
    k=CUES[tag]
    a,h,at=masks(k)
    print(at)
    if times is None:times=[(k['start']+k['stop'])//2]
    screens=frames(media(source),[i-k['start'] for i in times])
    out={}
    for i in times:
        p=np.array(screens[i-k['start']]).astype('f4')
        v=fade(i,*k['fade'])
        q=(1.-v*a[:,:,None])*(p*(1.-v*h[:,:,None]))+a[:,:,None]*[247.,238.,220.]*v
        out[i]=Image.fromarray(q.astype('u1'))
    sheet(out,label,times,925,1)
    sheet(out,label+'Telephone',times,390,1)
def down(t,a,b):
    x=max(.0,min(1.,(t-a)/(b-a)))
    return x*x*(3.-2.*x)
def tail(t):
    # Lift out the sentence, let quiet descend across the still living sky.
    # The emblem remains in the top right as the name arrives. The two
    # curves come to rest at different times.
    return (1.-.533*down(t,4945,4967))*(1.-.451*down(t,4967,5019))*(1.-down(t,5019,5114))
def dissolve(data,amount):
    if amount>=1.:return
    d=np.frombuffer(data,'u1')
    for plane,base in ((d[:W*H],16.),(d[W*H:],128.)):
        # Each input code goes through the same transfer function. Black and
        # neutral chroma are fixed points of the limited-range transfer.
        lut=np.rint((np.arange(256)-base)*amount+base).astype('u1')
        plane[:]=lut[plane]
def render(tag,label,sources,retag=None):
    k=CUES[tag];cover=prep(k)
    assert tag in ('Field','Piece','Title')
    prefix=Path('Renders','Prints')
    prefix.mkdir(exist_ok=True)
    path=prefix/(label+'.mp4')
    assert not path.exists()
    cmd=[ff.get_ffmpeg_exe(),'-hide_banner','-nostdin','-nostats','-n','-xerror','-v','error','-f','rawvideo','-video_size','1920x1080','-pix_fmt','yuv420p','-framerate','30','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-color_range','tv','-i','pipe:0','-an','-c:v','libx264','-threads','3','-preset','slow','-crf','10','-profile:v','high','-x264-params','keyint=30:min-keyint=1:open-gop=0:scenecut=35:aq-mode=3:ref=4:colorprim=bt709:transfer=bt709:colormatrix=bt709','-pix_fmt','yuv420p','-color_range','tv','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-movflags','+faststart','-video_track_timescale','15360','-movie_timescale','15360',str(path)]
    records=[read('Evidence/'+t+'-receipt.json') for t in sources]
    assert all(r['first']==p for r,p in zip(records,[k['start']]+[r['stop'] for r in records[:-1]]))
    assert records[-1]['stop']==k['stop']
    out=None if retag else sp.Popen(cmd,stdin=sp.PIPE)
    times=[];rawrows=[]
    for source,r in zip(sources,records):
        path0=media(source);old=read('Evidence/'+source+'-joins.json')
        assert sha(path0)==r['sha256']==old['sha256']
        dec=sp.Popen([ff.get_ffmpeg_exe(),'-nostdin','-v','error','-xerror','-threads','2','-i',str(path0),'-an','-fps_mode','passthrough','-threads','2','-pix_fmt','yuv420p','-f','rawvideo','pipe:1'],stdout=sp.PIPE)
        for j,i in enumerate(range(r['first'],r['stop'])):
            data=bytearray(dec.stdout.read(W*H*3//2))
            assert len(data)==W*H*3//2 and hashlib.sha256(data).hexdigest()==old['framehash'][j]
            a=fade(i,*k['fade'])
            dissolve(data,tail(i))
            if a>0:overlay(np.frombuffer(data,'u1'),cover,a)
            times.append([i,a])
            rawrows.append(hashlib.sha256(data).hexdigest())
            if out:out.stdin.write(data)
        assert not dec.stdout.read(1) and dec.wait()==0
    if out:
        out.stdin.close();assert out.wait()==0
    else:
        # First insert was supplied as Rec.709 codes but its H.264 VUI
        # did not propagate two colour tags. Preserve every single slice.
        oldpath=prefix/(retag+'.mp4')
        cmd=[ff.get_ffmpeg_exe(),'-nostdin','-n','-v','error','-xerror','-i',str(oldpath),'-an','-c:v','copy','-color_range','tv','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0','-movflags','+faststart','-video_track_timescale','15360','-movie_timescale','15360',str(path)]
        sp.run(cmd,check=True)
        assert parse(oldpath)==parse(path)
    n=k['stop']-k['start']
    check=movie_data(path,n)
    coded,planes=parse(path)
    assert len(coded)==len(planes)==len(times)==n
    recipe=dict(cue=k,file=path.as_posix(),command=cmd,bounds=cover[3],times=times,background_gain=[[t,tail(t)] for t,_ in times],source=[dict(tag=t,sha256=r['sha256']) for t,r in zip(sources,records)],yuv_before_encode=rawrows,letter_script=sha(Path(__file__)),face=sha(Path(typefaces[k['ink']])) if k['ink']!='hand' else sha(Path('Studio/inscriptionD.py')))
    write(dict(**recipe,sha256=sha(path),vcl=coded,yuv=planes,check=check),label)
    print('type',tag,label,n,recipe['bounds'],flush=True)
if __name__=='__main__':render(sys.argv[1],sys.argv[2],[x for x in sys.argv[3:] if not x.startswith('@')],next((x[1:] for x in sys.argv[3:] if x.startswith('@')),None))
