"""Retain the last nine decoded pictures. In the previous cut they form
a PBBBB... tail of the damaged-perch GOP. Try an independent conventional
AVC picture group first and verify every plane by content, never by eye."""
from assemble import *
import hashlib
base=Path('../06/Delivery/Review/01_Opening.mp4')
prev=read(Path('../06/Evidence/Checkpoint.json'))
assert prev['sha256']=='a50381f4b2c8504708eef2b59e050534fea0e7005ebd476a4a1b2a1d2d59ab68'
tool=[ff.get_ffmpeg_exe(),'-hide_banner','-nostdin','-loglevel','error','-xerror','-threads','1']
def tail():
    assert sha(base)==prev['sha256']
    start=2533
    src=sp.run([*tool,'-ss',str(start/30),'-i',str(base),'-an','-pix_fmt','yuv420p','-c:v','rawvideo','-threads','1','-f','rawvideo','-'],stdout=sp.PIPE,check=True).stdout
    assert len(src)==9*3110400
    digests=[hashlib.sha256(src[i:i+3110400]).hexdigest() for i in range(0,len(src),3110400)]
    assert digests==prev['yuv'][start:]
    return src
def stream(src,k=0):
    code=':'.join(['ref=2','bframes=0','no-deblock=1','8x8dct=0','no-mbtree=1','aq-mode=0','no-psy=1','trellis=0','deadzone-intra=0','deadzone-inter=0','no-dct-decimate=1','scenecut=0','no-fast-pskip=1','keyint=30','chroma-qp-offset=0'])
    if k:code+=':cqm4='+','.join([str(k)]*16)
    common=['-f','rawvideo','-s','1920x1080','-pix_fmt','yuv420p','-framerate','30','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-color_range','tv','-i','-','-an','-c:v','libx264','-threads','1','-qp',str(int(k!=0)),'-x264-params',code,'-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-color_range','tv']
    run=sp.run([*tool,*common,'-f','h264','pipe:1'],input=src,stdout=sp.PIPE,stderr=sp.PIPE)
    if run.returncode or run.stderr:print(run.returncode,run.stderr[:500])
    if run.returncode:return
    result=sp.run([*tool,'-f','h264','-i','-','-c:v','rawvideo','-pix_fmt','yuv420p','-threads','1','-f','rawvideo','-'],input=run.stdout,stdout=sp.PIPE,check=True).stdout
    assert len(result)==len(src)
    if result==src:
        print(k,'EXACT',len(run.stdout),run.stdout[:12]);return common
    changed=np.not_equal(np.frombuffer(src,'u1'),np.frombuffer(result,'u1')).sum()
    print(k,len(run.stdout),changed,run.stdout[:12])
if __name__=='__main__':
    src=tail()
    for k in [6,8,10,0]:
        s=stream(src[:3110400],k)
        if not s:continue
        s=stream(src,k)
        if s:
            log=dict(q=k,cmd=s,yuv=prev['yuv'][2533:])
            write(log,'NineSettings')
            break
