"""The untouched tail starts at native IDR 32. No new pictures here."""
from proofread import *
from conform import media,movie_data
from joins import parse
def split():
    source=media('PairFlight')
    p=Path('Masters/Retained/PairFlight_from_F1287.mp4')
    p.parent.mkdir(parents=True,exist_ok=True)
    head=read('Evidence/PairFlight-joins.json')
    assert sha(source)==head['sha256']
    cmd=[ff.get_ffmpeg_exe(),'-nostdin','-hide_banner','-n','-v','error','-xerror','-ss','1.066667','-i',str(source),'-map','0:v:0','-an','-c:v','copy','-movie_timescale','15360','-video_track_timescale','15360','-movflags','+faststart',str(p)]
    if not p.exists():sp.run(cmd,check=True)
    a,b=parse(p)
    print(len(a),len(b),'32',a==head['vcl'][32:],b==head['framehash'][32:])
    assert a==head['vcl'][32:] and b==head['framehash'][32:]
    display=movie_data(p,119)
    assert display['decoded_srgb']==read('Evidence/PairFlight-movie.json')['decoded_srgb'][32:]
    data=dict(source=str(source),sha256_original=head['sha256'],retained=str(p),sha256=sha(p),slices=a,yuv=b,check=display,command=cmd)
    write(data,'Kept1287')
if __name__=='__main__':split()
