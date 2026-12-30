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
            assert len(order)==136*9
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
def join(plan):
    distinct=[];films=[]
    offset=plan['first'];total=0
    for tag in plan['tags']:
        p=Path('Evidence')
        rec=read(p/(tag+'-receipt.json'));coded=read(p/(tag+'-joins.json'));display=read(p/(tag+'-movie.json'))
        assert rec['sha256']==coded['sha256']==display['sha256']
        assert sha(Path('Edits')/rec['edit']/'project.lock.json')==rec['lock']
        assert rec['first']==offset
        offset=rec['stop'];total+=rec['exposures']
        films.append((media(tag),rec['sha256'],coded['vcl'],coded['framehash'],display['decoded_srgb']))
        distinct.append([tag,rec['edit'],rec['first'],rec['stop'],rec['lock']])
    assert offset==plan['stop'] and total==48*(offset-plan['first'])
    prior=Path('..')/plan['previous']/plan['prefix_path']
    assert sha(prior)==plan['preserve']
    if plan['previous']=='03':
        a=read(Path('../03/Evidence/Conform-Main03.json'))
        sets=a['h264_vcl_sha256'],a['yuv420p_sha256'],a['picture_check']['decoded_srgb']
    else:
        a=read(prior.parents[2]/plan['prefix_receipt'])
        sets=a['vcl'],a['yuv'],a['check']['decoded_srgb']
    assert all(len(p)==plan['first'] for p in sets)
    assert all(p==q for p,q in zip(parse(prior),sets))
    assert sha(Path('..')/plan['previous']/'Edits'/plan['prior_revision']/'project.lock.json')==plan['prior_lock']
    take=gather(Path('Masters',plan['title']+'.mp4'),films,'Clean')
    movie=gather(Path('Delivery/Review/01_Opening.mp4'),[(prior,plan['preserve'],*sets),take],'Checkpoint')
    assert len(movie[3])==offset and sha(prior)==plan['preserve']
    assert movie[2][:plan['first']]==sets[0] and movie[3][:plan['first']]==sets[1]
    assert movie[3][plan['first']:]==take[3]
    report=dict(first=plan['first'],stop=offset,ranges=distinct,samples=total,prefix=str(prior),prefix_sha256=sha(prior),new_master=take[1],checkpoint=movie[1],cumulative=offset/30)
    write(report,'Register')
    print('Checked complete cut',offset,movie[1])
if __name__=='__main__':join(read(sys.argv[1]))
