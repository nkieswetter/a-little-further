"""Two rolls, one cut on a picture boundary. Do not transcode either film."""
from pathlib import Path
import json, shutil, sys, subprocess as sp,hashlib
import imageio_ffmpeg as ff
from proofread import sha,root,read,write
from conform import media,movie_data
from joins import parse
DONOR='1b941fdf069f3f60f80df0b4992599bd20319830592c41122f1de818fbe6d6a2'
CLOSED='c81c6cc2256e5a1230dd5a3cb464f80277165fd8407a2be4a62dd147ae563e47'
def same_file(p,b):
    if not p.exists():p.write_bytes(b)
    assert p.read_bytes()==b
def roll(tag,final=False):
    study=Path('../01/Delivery/Review/01_Clean.mp4').resolve()
    assert sha(study)==DONOR
    e=read(study.parents[2]/'Renders/Main13/complete.json')
    assert e['lock']==CLOSED and e['stop']==150 and e['first']==0
    result=read(root(tag)/'complete.json')
    assert e['kit']==result['kit'] and result['first']==0 and result['states']==['both']
    assert result['job'] in ('section','clean')
    last=result['stop'];expected=150+last
    rib=media(tag).resolve()
    assert result['files'][str(rib.relative_to(root(tag).resolve()).as_posix())]==sha(rib)
    label=('Conform-' if final else 'AtSpeed-')+tag
    if final:
        assert expected==477 and result['job']=='clean'
        dest=Path('Delivery/Review')
        dest.mkdir(parents=True,exist_ok=True)
        rt=dest/'02_The_Last_Rib.mp4'
        if not rt.exists():shutil.copyfile(rib,rt)
        assert sha(rib)==sha(rt)
        path=dest/'01_Opening.mp4'
    else:path=Path('Evidence',label+'.mp4')
    cuts=Path('Evidence',label+'.ffconcat')
    listing="ffconcat version 1.0\nfile '"+study.as_posix()+"'\nduration 5.000000\nfile '"+rib.as_posix()+"'\n"
    same_file(cuts,listing.encode('utf8'))
    cmd=[ff.get_ffmpeg_exe(),'-nostdin','-nostats','-hide_banner','-n','-v','error','-xerror',
        '-f','concat','-safe','0','-i',str(cuts),'-map','0:v:0','-map_metadata','-1','-map_chapters','-1',
        '-c:v','copy','-an','-video_track_timescale','15360','-movie_timescale','15360','-movflags','+faststart',str(path)]
    if not path.exists():sp.run(cmd,check=True)
    a,b=parse(study)
    c,d=parse(rib)
    p,q=parse(path)
    assert len(b)==150 and len(q)==expected and len(d)==last
    assert p==a+c, 'Coded pictures changed'
    assert q==b+d, 'Decoded YUV pictures changed'
    assert b[-1]!=d[0], 'Duplicate at match cut'
    checks=movie_data(path,expected)
    assert checks['decoded_srgb'][149]!=checks['decoded_srgb'][150]
    doc=dict(command=cmd,donor_lock=e['lock'],donor=sha(study),tag=tag,new_shot=sha(rib),new_lock=result['lock'],
        order='E13 + '+tag,first=0,exclusive=expected,yuv420p_sha256=q,all_decoded_yuv_pictures_equal=True,
        h264_vcl_sha256=p,all_vcl_in_order=True,changeover={str(i):q[i] for i in (148,149,150)},picture_check=checks)
    write(doc,label)
    print('Picture check',path,len(p),'ordered slices and',len(q),'decoded pictures equal at source and join.',checks['duration'],'seconds')
    return path
if __name__=='__main__':roll(sys.argv[1],'--final' in sys.argv[2:])

