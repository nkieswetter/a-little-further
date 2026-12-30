"""Media conformance with inverse BT.709 matrix and inverse display-transfer witness."""
import sys,subprocess as sp,hashlib,json,re
from pathlib import Path
import numpy as np
from PIL import Image
import imageio_ffmpeg as ff
from proofread import extract,root,read,write,sha
FMT='zscale=matrixin=709:transferin=709:primariesin=709:rangein=limited:primaries=709:transfer=iec61966-2-1:matrix=gbr:range=full,format=gbrp,format=rgb24'
def media(tag):
    a=read(root(tag)/'complete.json')
    mp4=[root(tag)/k for k in a['files'] if k.endswith('.mp4')][0]
    return mp4
def movie_data(movie,expected,save_native=None,examine=None,size=(1920,1080)):
    width,height=size
    raw=sp.run([ff.get_ffmpeg_exe(),'-hide_banner','-nostats','-v','info','-xerror','-threads','2','-i',str(movie),'-filter_threads','2','-vf','showinfo','-fps_mode','passthrough','-f','null','-'],stderr=sp.PIPE,check=True)
    log=raw.stderr.decode('utf8','replace')
    # Parse native presentation and colour on every frame.
    t=re.search(r'config in time_base:\s*(\d+)/(\d+), frame_rate: (\d+)/(\d+)',log)
    if t is None:raise ValueError(log[:900])
    num,den,fn,fd=map(int,t.groups())
    rows=re.findall(r'n:\s*(\d+)\s+pts:\s*(-?\d+)\s+pts_time:\s*([\d.]+).*?duration:\s*(\d+).*?fmt:([^ ]+) .*?s:(\d+)x(\d+) i:(\w)',log)
    assert len(rows)==expected,(len(rows),expected,log[:1605])
    assert fn/fd==30
    for i,(j,pts,tm,dur,px,w,h,sc) in enumerate(rows):
        assert (int(j)==i and int(pts)*num*30==i*den and int(dur)*num*30==den and (px,w,h,sc)==('yuv420p',str(width),str(height),'P')),(j,pts,dur,px,w,h,sc)
    assert 'Audio:' not in log and 'Video: h264' in log
    assert log.count('color_range:tv color_space:bt709 color_primaries:bt709 color_trc:bt709')>=expected
    data=dict(movie=movie.name,sha256=sha(movie),frames=len(rows),duration=expected/30,fps=[fn,fd],timebase=[num,den],all_exact_pts=True,profile=f'H.264 / yuv420p / limited BT.709 / progressive / {width}x{height} / silent',file_bytes=movie.stat().st_size)
    p=sp.Popen([ff.get_ffmpeg_exe(),'-v','error','-xerror','-threads','2','-i',str(movie),'-filter_threads','2','-vf',FMT,'-fps_mode','passthrough','-threads','2','-f','rawvideo','pipe:1'],stdout=sp.PIPE)
    hashed=[];witness={};mads=[];before=None
    for i in range(expected):
        raw=p.stdout.read(width*height*3)
        assert len(raw)==width*height*3
        hashed.append(hashlib.sha256(raw).hexdigest())
        pix=np.frombuffer(raw,'u1').reshape(height,width,3)
        if examine:examine(i,pix)
        if save_native and i in save_native:
            native=np.asarray(Image.open(save_native[i]).convert('RGB'))
            err=np.abs(pix.astype('i2')-native)
            witness[i]=dict(delta_mean=float(err.mean()),p95=float(np.percentile(err,95)),p99=float(np.percentile(err,99)),native=hashlib.sha256(native.tobytes()).hexdigest())
        if before is not None:mads.append(round(float(np.mean(np.abs(before.astype('i2')-pix[::6,::6]))),6))
        before=pix[::6,::6].copy()
    assert not p.stdout.read(1) and p.wait()==0
    data.update(decoded_srgb=hashed,successive_frame_mae=mads,witnesses=witness)
    return data
def check(tag):
    a,s,native,f,pp=extract(tag)
    d=movie_data(media(tag),len(f),{k-a['first']:v for k,v in native.items()})
    write(d,tag+'-movie')
    print(tag,d['sha256'],d['frames'],d['file_bytes'],max((r['delta_mean'] for r in d['witnesses'].values()),default=None))
    return d
if __name__=='__main__':
    for tag in sys.argv[1:]:check(tag)
