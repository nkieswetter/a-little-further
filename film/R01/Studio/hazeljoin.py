"""Use the complete validated groups either side of the one edited tree.
Read only the Golden route and its receipts. The two outer groups already
carry the approved motion, lighting, and wire handoff."""
from assemble import *
from proofread import extract
def crop(a,b):
    assert (a,b)in ((1741,1773),(1833,1861))
    f=Path('Masters',f'Hazel{a}-{b-1}.mp4')
    m=media('Golden')
    code=read('Evidence/Golden-joins.json')
    screen=read('Evidence/Golden-movie.json')
    g=read('Evidence/Golden-receipt.json')
    assert code['sha256']==screen['sha256']==sha(m)==g['sha256']
    assert g['taps']==48 and g['first']==1741 and g['stop']==1861
    points=slice(a-1741,b-1741)
    cmd=[ff.get_ffmpeg_exe(),'-hide_banner','-nostdin','-v','error','-xerror','-ss',str((a-1741)/30.),'-i',str(m),'-c:v','copy','-frames:v',str(b-a),'-map','0:v:0','-map_chapters','-1','-map_metadata','-1','-video_track_timescale','15360','-movie_timescale','15360','-movflags','+faststart','-an','-n',str(f)]
    if not f.exists():sp.run(cmd,check=True)
    v,y=parse(f)
    assert v==code['vcl'][points] and y==code['framehash'][points],(len(v),len(y))
    rgb=movie_data(f,b-a)['decoded_srgb']
    assert rgb==screen['decoded_srgb'][points]
    rec=dict(first=a,stop=b,source=str(m),sha256=sha(f),source_hash=sha(m),movie=f.as_posix(),command=cmd,vcl=v,planes=y,srgb=rgb)
    write(rec,'Hazel'+str(a))
    print(a,b-1,len(rgb),'retained original VCL / YUV / RGB')
def proof():
    receipt=read('Evidence/Notch-receipt.json')
    s=extract('Notch')[1];g=extract('Golden')[1][32*48:92*48]
    assert len(s)==len(g)==60*48
    assert receipt['taps']==48
    # Use exact approved matrices and actor records on both sides.
    keys=['global_t','key','bay','bend','centre','clearance','clump','corn','length','mount','positions','eye','vp']
    metric={k:float(abs(np.array([q[k]for q in g])-np.array([q[k]for q in s])).max())for k in keys}
    assert max(metric.values())<1.e-8
    controls={'source':read('Evidence/Golden-receipt.json')['sha256'],'new':receipt['sha256'],
       'first':1773,'stop':1833,'present':2880,'original_compare':'Golden-versus.json (E15, all 5760 samples)',
       'unchanged':metric,'spans':[[1741,1772,'Golden'],[1773,1832,'Notch'],[1833,1860,'Golden']],
       'explanation':'Correct a windward shoot that detached visually behind the head of barley. Only the two groups crossing its path are replaced. Preserve the initial approach and the full final wire transfer, including F1859 and F1860 exactly.'}
    print('Notch',metric)
    write(controls,'Notch-versus')
if __name__=='__main__':
    if 'proof'in sys.argv:proof()
    else:
        crop(1741,1773)
        crop(1833,1861)

