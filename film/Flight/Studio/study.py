"""Native crops and direct frame comparison for the review team. Never a movie source."""
from proofread import *
from conform import FMT,media
from PIL import ImageDraw,ImageFont
prior=Path('../R01/Delivery/Review/01_Opening.mp4')
def frames(path,ids):
    ids=sorted(set(ids))
    # seek near the first chosen presentation timestamp
    start=max(0,ids[0]-4)
    vf="select='"+'+'.join('eq(n,%d)'%(k-start) for k in ids)+"',"+FMT
    cmd=[ff.get_ffmpeg_exe(),'-nostdin','-v','error','-xerror','-ss','%.9f'%(start/30.),'-threads','2','-i',str(path),'-filter_threads','2','-vf',vf,'-an','-fps_mode','passthrough','-frames:v',str(len(ids)),'-f','rawvideo','pipe:1']
    p=sp.Popen(cmd,stdout=sp.PIPE)
    ims={}
    for key in ids:
        data=p.stdout.read(1920*1080*3)
        assert len(data)==1920*1080*3
        ims[key]=Image.frombytes('RGB',(1920,1080),data)
    assert not p.stdout.read(1) and p.wait()==0
    return ims
def sheet(im,name,items,w=480,cols=3,crop=None):
    tiles=[]
    for key in items:
        a=im[key]
        if isinstance(a,Path):a=Image.open(a).convert('RGB')
        if crop:a=a.crop(crop)
        ww=w or a.width
        h=round(ww*a.height/a.width)
        if ww!=a.width:a=a.resize((ww,h),Image.Resampling.LANCZOS)
        tiles.append(a)
    single=len(tiles)==1
    row=h+int(not single)*20
    canvas=Image.new('RGB',(ww*min(cols,len(items)),row*((len(items)+cols-1)//cols)),(21,19,18))
    dr=ImageDraw.Draw(canvas)
    for i,a in enumerate(tiles):
        x=i%cols*ww;y=i//cols*row
        canvas.paste(a,(x,y))
        if not single:dr.text((x+5,y+h+1),str(items[i]),font=ImageFont.load_default(size=14),fill=(233,220,195))
    canvas.save(Path('Evidence',name+'.jpg'),quality=98,subsampling=0)
def view(tag,name,ids,w,cols,crop=None):
    if tag=='old':im=frames(prior,ids)
    elif tag.startswith(':'):im=frames(Path(tag[1:]),ids)
    elif tag.startswith('+'):im=frames(media(tag[1:]),ids)
    else:
        im={}
        for path,a in units(tag):
            for k in ids:
                n=path/f'both_{k:03d}.png'
                if n.exists() and a['first']<=k<a['stop']:im[k]=n
    sheet(im,name,ids,w,cols,crop)
def contrast(tag,pairs,name,w,crop=None):
    new=extract(tag)[2];old=frames(prior,[k for k,j in pairs])
    im={}
    for k,j in pairs:
        im[f'F{k}   Director 06']=old[k]
        im[f'F{k}   {tag}']=new[j]
    sheet(im,name,list(im),w,2,crop)
