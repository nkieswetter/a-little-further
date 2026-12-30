"""Close just the inherited nine pictures under the film's AVC High
profile. Use ordinary intra slices, test each by decoding, and choose the
standard raw I_PCM mode in any slice which would change even one code.
All input bytes are the checked YUV of the locked original."""
from nine import *
import re
pack=60
width=1920
height=1080
def enc(src,block=pack,scale=(13,8,5)):
    order=','.join(str(scale[(j&1)+((j>>2)&1)]) for j in range(16))
    params='ref=1:bframes=0:cabac=0:no-deblock=1:8x8dct=0:no-mbtree=1:aq-mode=0:no-psy=1:trellis=0:deadzone-intra=0:deadzone-inter=0:no-dct-decimate=1:scenecut=0:no-fast-pskip=1:keyint=1:chroma-qp-offset=0:aud=1:repeat-headers=1:slice-max-mbs='+str(block)+':cqm4='+order
    tone=['-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-color_range','tv']
    cmd=[*tool,'-f','rawvideo','-s','1920x1080','-pix_fmt','yuv420p','-framerate','30',*tone,'-i','-','-an','-c:v','libx264','-threads','1','-qp','1','-preset','veryfast','-x264-params',params,*tone,'-f','h264','pipe:1']
    data=sp.run(cmd,input=src,stdout=sp.PIPE,check=True).stdout
    return data,cmd
def unpack(data):
    return [p for p in re.split(rb'\x00\x00\x00?\x01',data)if p]
def pixels(data):
    return sp.run([*tool,'-f','h264','-i','pipe:0','-an','-pix_fmt','yuv420p','-c:v','rawvideo','-threads','1','-fps_mode','passthrough','-f','rawvideo','-'],input=data,stdout=sp.PIPE,check=True).stdout
def yuv(buf):
    p=np.frombuffer(buf,'u1').reshape(-1,3110400)
    for i,j,m in [(0,2073600,1),(2073600,2592000,2),(2592000,3110400,2)]:
        channel=p[:,i:j].reshape(len(p),height//m,width//m)
        yield np.pad(channel,((0,0),(0,8//m),(0,0)),mode='edge')
def units420(src):
    out=[]
    for a,step in zip(yuv(src),(16,8,8)):
        r=a.reshape(len(a),68,step,120,step).transpose(0,1,3,2,4)
        out.append(r.reshape(len(r),68*120,-1))
    return np.concatenate(out,axis=2)
def compare(src,raw):
    a=units420(src)
    b=units420(raw)
    assert a.shape==b.shape
    bad=(a!=b).any(axis=-1)
    print('MB count with changed codes',np.sum(bad,axis=1),flush=True)
    return a,bad

def plain(body):
    return re.sub(rb'\x00\x00\x03(?=[\x00-\x03])',b'\x00\x00',body)
def escape(body):
    assert b'\0\0' not in body or b'\0\0' not in body[32:]
    return re.sub(rb'\x00\x00(?=[\x00-\x03])',b'\x00\x00\x03',body)
class Reader:
    def __init__(self,payload):
        self.bits=''.join(format(n,'08b') for n in plain(payload[:40]))
        self.i=0
    def raw(self,n):
        p=self.i
        self.i+=n
        assert self.i<len(self.bits)
        return int(self.bits[p:self.i],2)
    def ue(self):
        i=self.bits.index('1',self.i)-self.i
        return self.raw(2*i+1)-1
    def se(self):
        n=self.ue()
        return (n+1)//2 if n%2 else -(n//2)
def parameters(units):
    sps=set(e for e in units if e[0]&31==7)
    pps=set(e for e in units if e[0]&31==8)
    assert len(sps)==len(pps)==1
    s=Reader(next(iter(sps))[1:])
    profile=s.raw(8);constraints=s.raw(8);level=s.raw(8)
    assert profile==100 and level==40 and s.ue()==0 and s.ue()==1 and s.ue()==s.ue()==0
    assert s.raw(1)==s.raw(1)==0
    width_bits=s.ue()+4
    order=s.ue()
    assert order==2
    ref=s.ue()
    assert s.raw(1)==0 and s.ue()==119 and s.ue()==67 and s.raw(1)==1
    b=Reader(next(iter(pps))[1:])
    assert b.ue()==b.ue()==b.raw(1)==b.raw(1)==b.ue()==0
    b.ue();b.ue();b.raw(1);b.raw(2)
    qp=b.se()+26
    b.se();b.se()
    assert b.raw(1)==1
    b.raw(1)
    assert b.raw(1)==0
    return width_bits,qp
def header(nal,width_bits):
    assert nal[0]==0x65
    b=Reader(nal[1:])
    start=b.ue()
    assert b.ue()in (2,7) and b.ue()==0
    assert b.raw(width_bits)==0
    frame=b.ue()
    b.raw(2)
    delta=b.se()
    assert b.ue()==1
    return start,b.bits[:b.i]
def bytepad(bits):
    bits+='0'*(-len(bits)%8)
    return int(bits,2).to_bytes(len(bits)//8,'big')
def exact_slice(prefix,blocks):
    # 25 is the I_PCM macroblock type in an I slice, unsigned Exp-Golomb.
    code='000011010'
    parts=[bytepad(prefix+code),blocks[0].tobytes()]
    token=bytepad(code)
    for mb in blocks[1:]:
        parts.extend((token,mb.tobytes()))
    return b'\x65'+escape(b''.join(parts)+b'\x80')
def code(src,block=pack,scale=(13,8,5)):
    raw,cmd=enc(src,block,scale)
    values,bad=compare(src,pixels(raw))
    units=unpack(raw)
    width_bits,qp=parameters(units)
    print('profile 100 level 40 width',width_bits,'qp',qp)
    emitted=[]
    ff=-1;changed=[];begin=0
    for k,unit in enumerate(units):
        ty=unit[0]&31
        if ty==9:
            ff+=1
            assert not begin or begin==8160
            begin=0
        elif ty==5:
            start,prefix=header(unit,width_bits)
            assert start==begin and ff>=0
            end=min(start+block,8160)
            if bad[ff,start:end].any():
                changed.append([ff,start,end])
                unit=exact_slice(prefix,values[ff,start:end])
            begin=end
        else:
            assert ty in (6,7,8)
        emitted.append(b'\0\0\0\1'+unit)
    assert begin==8160 and ff+1==len(values)
    coded=b''.join(emitted)
    print('exact fallback slices',len(changed),'bytes',len(coded),flush=True)
    d=pixels(coded)
    if d!=src:
        compare(src,d)
        raise ValueError('sample changed')
    return coded,dict(command=cmd,profile=100,level=40,frames=len(values),blocks_per_slice=block,pcm=changed,pure_intra=True,verified=True)

def finish():
    src=tail()
    buf,evidence=code(src)
    name=Path('Masters','Exact2533-2541.mp4')
    cmd=[*tool,'-fflags','+genpts','-f','h264','-framerate','30','-i','pipe:0','-an','-map_metadata','-1','-c:v','copy','-video_track_timescale','15360','-movie_timescale','15360','-movflags','+faststart','-n',str(name)]
    if not name.exists():sp.run(cmd,input=buf,check=True)
    v,y=parse(name)
    assert len(v)==9*(8160//pack) and y==prev['yuv'][2533:]
    rgb=movie_data(name,9)['decoded_srgb']
    assert rgb==prev['check']['decoded_srgb'][2533:]
    # Test the exact preceding unit and the remuxed sequence in one
    # decoder without a reset, including the profile transition.
    def wire(p):
        return sp.run([*tool,'-i',str(p),'-c:v','copy','-bsf:v','h264_mp4toannexb','-f','h264','pipe:1'],stdout=sp.PIPE,check=True).stdout
    pre=media('RivenEnd')
    join=wire(pre)+wire(name)
    combo=pixels(join)
    assert len(combo)==(62+9)*3110400
    assert combo[-len(src):]==src,'joined decode failed'
    whole=[hashlib.sha256(combo[j:j+3110400]).hexdigest() for j in range(0,len(combo),3110400)]
    assert whole==read('Evidence/RivenEnd-joins.json')['framehash']+y
    evidence.update(first=2533,stop=2542,movie=name.as_posix(),sha256=sha(name),source=base.as_posix(),source_sha256=prev['sha256'],mux=cmd,
        decoded_yuv_same=True,decoded_srgb_same=True,vcl=v,planes=y,srgb=rgb,slices_per_frame=8160//pack,joined_to=sha(pre),combined_verified=len(whole),
        method='Each IDR contains 136 independent CAVLC slices, with deblocking disabled. When intra transform coding changed a visible source code, that entire slice was stored in native I_PCM macroblocks. Both the standalone file and its continuous decode with the actual 62-frame shot must match every input byte.')
    write(evidence,'Exact2533')
    print('Exact AVC High. All 9 YUV + sRGB, 71 continuous YUV. bytes',name.stat().st_size)
if __name__=='__main__':finish()
