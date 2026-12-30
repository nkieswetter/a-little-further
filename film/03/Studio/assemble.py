"""Two rolls, one cut on a picture boundary. Do not transcode either film."""
from pathlib import Path
import json, sys, subprocess as sp,hashlib
import imageio_ffmpeg as ff
from proofread import sha,root,read,write
from conform import media,movie_data
from joins import parse
DONOR='b58a625bab47ac49bb573251b9d24307977e43a4fdd184126a82c420f3aabda8'
CLOSED='e80a5c98bf37dc85ba67d71d1a7f4b6841c0c377bf1e18c27011d3512a2d97ce'
def same_file(p,b):
    if not p.exists():p.write_bytes(b)
    assert p.read_bytes()==b
def roll(tag,final=False):
    study=Path('../02/Delivery/Review/01_Opening.mp4').resolve()
    assert sha(study)==DONOR
    e=read(study.parents[2]/'Renders/Main17/complete.json')
    assert e['lock']==CLOSED and e['stop']==327 and e['first']==0
    result=read(root(tag)/'complete.json')
    assert e['kit']==result['kit'] and result['first']==0 and result['states']==['both']
    assert result['job'] in ('section','clean')
    last=result['stop'];expected=477+last
    rib=media(tag).resolve()
    assert result['files'][str(rib.relative_to(root(tag).resolve()).as_posix())]==sha(rib)
    locks=[result['lock']]
    if final:
        selection=read('Evidence/Cut04.json')
        assert selection['retained']==132 and selection['replaced']==39 and selection['samples']==8208
        locks=selection['locks']
        assert locks[0]==result['lock'] and locks[1]==sha('Edits/E04/project.lock.json')
        rib=Path(selection['path']).resolve()
        assert sha(rib)==selection['sha256'] and selection['matched_vcl'] and selection['decoded_yuv_equal']
    label=('Conform-' if final else 'AtSpeed-')+tag
    if final:
        assert expected==648 and result['job']=='clean'
        dest=Path('Delivery/Review')
        dest.mkdir(parents=True,exist_ok=True)
        path=dest/'01_Opening.mp4'
    else:path=Path('Evidence',label+'.mp4')
    cuts=Path('Evidence',label+'.ffconcat')
    listing="ffconcat version 1.0\nfile '"+study.as_posix()+"'\nduration 15.900000\nfile '"+rib.as_posix()+"'\n"
    same_file(cuts,listing.encode('utf8'))
    cmd=[ff.get_ffmpeg_exe(),'-nostdin','-nostats','-hide_banner','-n','-v','error','-xerror',
        '-f','concat','-safe','0','-i',str(cuts),'-map','0:v:0','-map_metadata','-1','-map_chapters','-1',
        '-c:v','copy','-an','-video_track_timescale','15360','-movie_timescale','15360','-movflags','+faststart',str(path)]
    if not path.exists():sp.run(cmd,check=True)
    a,b=parse(study)
    c,d=parse(rib)
    p,q=parse(path)
    assert len(b)==477 and len(q)==expected and len(d)==last
    assert p==a+c, 'Coded pictures changed'
    assert q==b+d, 'Decoded YUV pictures changed'
    assert b[-1]!=d[0], 'Duplicate at match cut'
    checks=movie_data(path,expected)
    assert checks['decoded_srgb'][476]!=checks['decoded_srgb'][477]
    doc=dict(command=cmd,donor_lock=e['lock'],donor=sha(study),tag=tag,new_shot=sha(rib),new_lock=result['lock'],source_locks=locks,
        order='E13 and E17 + '+tag,first=0,exclusive=expected,yuv420p_sha256=q,all_decoded_yuv_pictures_equal=True,
        h264_vcl_sha256=p,all_vcl_in_order=True,changeover={str(i):q[i] for i in (475,476,477,478)},picture_check=checks)
    write(doc,label)
    print('Picture check',path,len(p),'ordered slices and',len(q),'decoded pictures equal at source and join.',checks['duration'],'seconds')
    return path
if __name__=='__main__':roll(sys.argv[1],'--final' in sys.argv[2:])
