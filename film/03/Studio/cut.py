"""The Turn. Recut only the two passages with insufficient back-wall coverage.
Use strictly the selected verified H.264 frames and their recorded schedule."""
from pathlib import Path
from proofread import read,write,sha,root,extract,units
from conform import movie_data,media,ff
from joins import parse
from assemble import same_file
import subprocess as sp,sys,json
import numpy as np
MASTER=Path('Masters/03_The_Turn.mp4')
SPLITS=(('Rise04',49,60),('Dive04',128,156))
def materials(tag,head,ref,first,stop,lock):
    a,s,n,f,pp=extract(tag)
    s0=ref[1][first*48:stop*48]
    assert a['job']=='section' and (a['first'],a['stop'])==(first,stop)
    assert len(s)==len(s0)==a['samples']==(stop-first)*48
    assert a['observation']['status']=='SAMPLED' and not a['observation']['gaps']
    assert a['kit']==head['kit'] and a['lock']==lock
    assert all(q['active']==ref[-1][0]['active'] and q['weights']==[.16,.34,.34,.16] and q['precision']==ref[-1][0]['precision'] for q in pp)
    assert all(q['ground_hash']!=ref[-1][0]['ground_hash'] for q in pp)
    keys=['t','global_t','j','eye','vp','pose','vertices','indices','veil','sheets','bearing','landmarks','lens','range_mm','screen','key','window']
    equal={k:sum(p[k]==q[k] for p,q in zip(s0,s)) for k in keys}
    assert min(equal.values())==len(s),equal
    archive=read('Evidence/'+tag+'-joins.json')
    assert archive['ordered_slices_match'] and archive['decoded_planes_match'] and archive['sha256']==sha(media(tag))
    assert read('Evidence/'+tag+'-witness.json')['sampling']==48
    print(tag,'match all',len(s),'samples')
    return dict(first=first,stop=stop,tag=tag,lock=lock,matched=equal,frame_hashes=[x['rgb'] for x in f],native=n,stats=f)
def picturecut(tag='Main03'):
    ref=extract(tag);head=ref[0]
    assert head['samples']==8208 and head['job']=='clean'
    assert read('Evidence/Main03-joins.json')['sha256']==sha(media(tag))
    assert sha('Edits/E03/project.lock.json')==head['lock']
    lock=sha('Edits/E04/project.lock.json')
    edits=[materials(k,head,ref,a,b,lock) for k,a,b in SPLITS]
    chosen={k:v for k,v in ref[2].items()}
    rgb=[x['rgb'] for x in ref[3]]
    selected=list(ref[3])
    for e in edits:
        selected[e['first']:e['stop']]=e.pop('stats')
        chosen.update(e.pop('native'))
        rgb[e['first']:e['stop']]=e.pop('frame_hashes')
    assert len(chosen)==12 and len(set(rgb))==171
    spans=[]
    def piece(p,i,j,source):
        if spans:assert spans[-1]['stop']==i
        else:assert i==0
        assert j>i and p.exists()
        spans.append(dict(file=p.resolve().as_posix(),sha256=sha(p),first=i,stop=j,source=source))
    for p,r in units(tag):
        i,j=r['first'],r['stop']
        path=p/'03_The_Turn.mp4'
        assert r['files'][path.name]==sha(path)
        # Preserve closed prefixes even inside a chapter up to the first
        # inter-picture dependency across the visible repair.
        if i in (48,120):
            assert j==i+12
            key='Lead%d'%(477+i)
            prefix=Path('Evidence',key+'.mp4')
            proof=read('Evidence/'+key+'.json')
            assert proof['source_sha']==sha(path) and proof['checked']['sha256']==sha(prefix)
            assert proof['all_vcl'] and proof['all_decoded']
            piece(prefix,i,i+proof['kept'],tag)
            k,a,b=SPLITS[0 if i==48 else 1]
            piece(media(k),a,b,k)
        elif 128<=i<156:
            assert j<=156
            continue
        else:piece(path,i,j,tag)
    assert spans[-1]['stop']==171
    assert sum(m['stop']-m['first'] for m in spans if m['source']==tag)==132
    listing=Path('Evidence/Sections04.ffconcat')
    text='ffconcat version 1.0\n'
    coded=[];planes=[]
    for m in spans:
        f=Path(m['file'])
        length=m['stop']-m['first']
        text+="file '"+m['file']+"'\n"+'duration %.9f\n'%(length/30)
        c,d=parse(f)
        assert len(d)==length
        coded.extend(c);planes.extend(d)
    assert len(planes)==171 and len(set(planes))==171
    same_file(listing,text.encode('utf8'))
    MASTER.parent.mkdir(exist_ok=True)
    # The two handover chapters at F633 and F635 contain two packets
    # each. They have no B-frames or two-frame lead, so concatenating
    # their original DTS would jump backwards at the next regular IDR.
    # Keep PTS and VCL intact. Set a uniform two-frame decode lead on
    # the 30 Hz, 15360-tick track and confirm every presentation again.
    assert len(coded)==171
    cmd=[ff.get_ffmpeg_exe(),'-nostdin','-nostats','-hide_banner','-n','-v','error','-xerror',
      '-f','concat','-safe','0','-i',str(listing),'-map','0:v:0','-map_metadata','-1','-map_chapters','-1',
      '-c:v','copy','-bsf:v','setts=pts=PTS:dts=(N-2)*512','-an','-video_track_timescale','15360','-movie_timescale','15360','-movflags','+faststart',str(MASTER)]
    if not MASTER.exists():sp.run(cmd,check=True)
    c,d=parse(MASTER)
    assert c==coded and d==planes
    black=[]
    def view(i,x):
        b=x[::3,::3]
        black.append(round(float((np.max(b,axis=2)<3).mean()),7))
    screen=movie_data(MASTER,171,chosen,view)
    print('cut',len(planes),'slices',len(coded),'max black',max(black),'native comparisons',len(screen['witnesses']))
    assert max(black)<.0005 and len(screen['witnesses'])==12
    assert [x['frame'] for x in selected]==list(range(171))
    cost={k:float(np.mean([x[k]/1000 for x in selected[79:]])) for k in ('wall_ms','build_ms','diagnostic_ms')}
    print('Moving F556-647',cost)
    cut=dict(motion_s=cost,path=MASTER.as_posix(),sha256=sha(MASTER),command=cmd,schedule=spans,locks=[head['lock'],lock],edits=edits,
        selected_rgb=rgb,retained=132,replaced=39,samples=8208,matched_vcl=True,decoded_yuv_equal=True,unique_frames=171,signal=screen,black_fraction=black)
    write(cut,'Cut04')
if __name__=='__main__':picturecut()
