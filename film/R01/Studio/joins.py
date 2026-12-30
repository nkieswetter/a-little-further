"""Read-only check of each original H.264 chapter against ASHEN's finished file.
Picture slices and all decoded YUV planes must survive the managed join in order."""
from pathlib import Path
import sys,json,re,hashlib,subprocess
from proofread import root,read,write,sha,units
from conform import media
import imageio_ffmpeg as ff
def extract(p,cmd):
    return subprocess.run([ff.get_ffmpeg_exe(),'-nostdin','-v','error','-xerror','-threads','2','-i',str(p),'-map','0:v:0','-an',*cmd,'pipe:1'],check=True,stdout=subprocess.PIPE).stdout
def parse(p):
    coded=extract(p,['-c:v','copy','-bsf:v','h264_mp4toannexb','-f','h264'])
    slices=[hashlib.sha256(b).hexdigest() for b in re.split(rb'\x00\x00\x00?\x01',coded) if b and b[0]&31 in (1,5)]
    rows=extract(p,['-fps_mode','passthrough','-threads','2','-pix_fmt','yuv420p','-c:v','rawvideo','-hash','sha256','-f','framehash']).decode().splitlines()
    images=[r.split(',')[-1].strip() for r in rows if r and not r.startswith('#')]
    assert images and len(slices)>=len(images)
    return slices,images
def check(tag):
    d=root(tag);m=media(tag);z=read(d/'complete.json');parts=[]
    assert z['states']==['both']
    for p,chapter in units(tag):
        u=read(p/'run.json')
        assert u['error']=='GL_NO_ERROR' and u['frames']
        assert (u['kit'],u['lock'])==(z['kit'],z['lock'])
        f=p/m.name
        assert f.exists() and sha(f)==chapter['files'][m.name]
        parts.append((u['first'],u['completed_until'],f))
    parts.sort()
    t=z['first']
    packet,decoded,history=[],[],[]
    assert len(parts)==z['chapters']
    for i,j,p in parts:
        assert t==i
        t=j
        a,b=parse(p)
        assert len(b)==j-i
        packet.extend(a);decoded.extend(b)
        history.append(dict(first=i,stop=j,file=str(p),bytes=p.stat().st_size,sha256=sha(p),slices=len(a),pictures=len(b),entry=b[0],exit=b[-1]))
    assert t==z['stop'] and len(decoded)==z['pictures']
    a,b=parse(m) if len(parts)>1 else (packet,decoded)
    assert a==packet and b==decoded
    combined=dict(shot=tag,chapters=history,movie=str(m),sha256=sha(m),vcl_slices=len(a),pictures=len(b),ordered_slices_match=True,decoded_planes_match=True,
        log='Compare ordered SHA-256 digests for type 1 and 5 VCL units in an Annex B stream, then all decoded 8-bit YUV420 pictures from individual parts versus the finished track. Exclude container and VUI data from VCL test. Presentation timing, signals and colour verified separately. A single unit uses the original stream itself.',vcl=a,framehash=b)
    print(tag,len(parts),'units',len(a),'matching slices',len(b),'matching pictures')
    write(combined,tag+'-joins')
if __name__=='__main__':
    for name in sys.argv[1:]:check(name)
