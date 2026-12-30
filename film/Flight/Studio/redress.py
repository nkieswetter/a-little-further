"""Join approved 30 Hz production units. A compatible picture is always copied.
Independently verify display codes, plane hashes, sequence and every timestamp."""
from pathlib import Path
import json,sys,subprocess as sp
import numpy as np
from conform import media,movie_data,ff
from proofread import read,sha,root,write
from joins import parse
def immutable(p,s):
    if not p.exists():p.write_bytes(s)
    assert p.read_bytes()==s
def gather(path,parts,label):
    sequence=[];ss=[];yuv=[];rgb=[];sources=[]
    cuts=[];n=0;slice_counts=[]
    for p,expected,order,planes,srgb in parts:
        assert sha(p)==expected and len(planes)==len(srgb)
        if len(order)!=len(planes):
            assert n==2533 and len(planes)==9 and p.name=='Exact2533-2541.mp4'
            assert len(order)==9*136
            slice_counts.extend([136]*9)
        else:slice_counts.extend([1]*len(planes))
        if n:
            cuts.append(n)
            assert yuv[-1]!=planes[0],'check the match at '+str(n)
        n+=len(planes)
        sources.append(dict(file=p.resolve().as_posix(),sha256=expected,count=len(planes)))
        sequence.append("file '"+p.resolve().as_posix()+"'\nduration %.12f\n"%(len(planes)/30))
        ss.extend(order);yuv.extend(planes);rgb.extend(srgb)
    edits=Path('Evidence',(label+'Exact' if label=='Checkpoint' else label)+'.ffconcat')
    immutable(edits,("ffconcat version 1.0\n"+''.join(sequence)).encode('utf8'))
    path.parent.mkdir(parents=True,exist_ok=True)
    cmd=[ff.get_ffmpeg_exe(),'-nostdin','-nostats','-hide_banner','-n','-v','error','-xerror',
        '-f','concat','-safe','0','-i',str(edits),'-map','0:v:0','-map_metadata','-1','-map_chapters','-1',
        '-c:v','copy','-bsf:v','setts=pts=PTS:dts=(N-2)*512','-an','-video_track_timescale','15360',
        '-movie_timescale','15360','-movflags','+faststart',str(path)]
    if not path.exists():sp.run(cmd,check=True)
    x,y=parse(path)
    assert x==ss,'altered slice'
    assert y==yuv,'decoded plane change'
    borders=[];luma=[]
    def sample(i,f):
        q=f[::5,::5]
        borders.append(round(float((np.max(q,axis=2)<4).mean()),7))
        luma.append(round(float(q.mean()),6))
    chk=movie_data(path,n,examine=sample)
    assert rgb==chk['decoded_srgb']
    assert len(x)==sum(slice_counts)
    assert chk['frames']==len(slice_counts)==len(y)==n
    log=dict(source=sources,output=str(path),sha256=sha(path),command=cmd,joins=cuts,matched_slices=True,matched_decoded_planes=True,matched_display=True,vcl=ss,slices_per_picture=slice_counts,yuv=yuv,check=chk,black_fraction=borders,display_mean=luma)
    write(log,label)
    print(label,n,'pictures in order, three matches, PTS checked. Changes at joins',[(i,chk['successive_frame_mae'][i-1]) for i in cuts],'darkest',min(luma),'max black',max(borders),flush=True)
    return path,sha(path),ss,yuv,rgb
R01='677ae58fa3f9d048a6bf2751480e936be95f90f3103250a8b3c5bd72b9fbc7ae'
def old():
    p=Path('../R01/Delivery/Review/01_Opening.mp4')
    d=read('../R01/Evidence/Checkpoint.json')
    assert sha(p)==d['sha256']==R01
    assert d['slices_per_picture']==[1]*2533+[136]*9 and len(d['yuv'])==2542
    return p,R01,d['vcl'],d['yuv'],d['check']['decoded_srgb']
def piece(tag,n):
    if tag.startswith('@'):
        rec=read('Evidence/'+tag[1:]+'.json')
        assert rec['cue']['start']==n
        assert rec['cue']['stop']==n+len(rec['yuv'])
        assert all(q['sha256']==sha(media(q['tag']))for q in rec['source'])
        return Path(rec['file']),rec['sha256'],rec['vcl'],rec['yuv'],rec['check']['decoded_srgb']
    rec=read('Evidence/'+tag+'-receipt.json')
    coded=read('Evidence/'+tag+'-joins.json');display=read('Evidence/'+tag+'-movie.json')
    assert rec['sha256']==coded['sha256']==display['sha256']
    assert sha(Path('Edits')/rec['edit']/'project.lock.json')==rec['lock']
    assert rec['first']==n and rec['stop']==n+len(coded['framehash'])
    assert rec['exposures']==48*(rec['stop']-n)
    return media(tag),rec['sha256'],coded['vcl'],coded['framehash'],display['decoded_srgb']
def plumage(tag,dest='Wing',label='WingEdit'):
    # Assemble directly from the original compact source clips. Replace just
    # the isolated 119-picture bank. No recompression or cut in a GOP.
    prior=old()
    r=read('../R01/Evidence/Checkpoint.json')
    v=read('Evidence/Cut10.json')
    assert v['yuv'][:2542]==prior[3] and len(v['yuv'])==5124
    assert v['sha256']==sha(Path(v['output']))
    assert v['slices_per_picture']==[1]*2533+[136]*9+[1]*2582
    clips=list(r['source'])
    for ch in ['07','08','09','10']:
        z=read('Evidence/Cut'+ch+'.json')
        assert z['source'][0]['count']==sum(i['count']for i in clips)
        clips.extend(z['source'][1:])
    count=0;index=0;parts=[];patched=0
    for q in clips:
        p=Path(q['file']);last=count+q['count']
        end=index+sum(v['slices_per_picture'][count:last])
        if count==1287:
            assert last==1406 and p.name=='R01_Outspread.mp4'
            nxt=piece(tag,count)
            assert len(nxt[3])==q['count'] and len(nxt[2])==len(nxt[3])
            parts.append(nxt);patched+=1
        else:
            parts.append((p,q['sha256'],v['vcl'][index:end],v['yuv'][count:last],v['check']['decoded_srgb'][count:last]))
        count=last;index=end
    assert patched==1 and count==5124 and index==len(v['vcl'])
    prod=gather(Path('Delivery',dest,'01_Opening.mp4'),parts,label)
    masks={}
    for k,s,a in [('slices',2,v['vcl']),('planes',3,v['yuv']),('display',4,v['check']['decoded_srgb'])]:
        assert len(prod[s])==len(a)
        delta=[i for i,(x,y) in enumerate(zip(prod[s],a)) if x!=y]
        assert 0<len(delta)<=119 and min(delta)>=1287 and max(delta)<=1405
        masks[k]=delta
    write(dict(film=prod[1],original=v['sha256'],allowed_inclusive=[1287,1405],changed=masks,all_other_decoded_matches=5005),label+'Scope')
    print('full cut protected, 5005 outside exact, differences', {k:len(q)for k,q in masks.items()})
if __name__=='__main__':plumage(sys.argv[1])

