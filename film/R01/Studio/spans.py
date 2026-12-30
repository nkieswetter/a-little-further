"""Editorial conform. All inputs taken at closed boundaries apart from
the inherited dark tail. The tail must match exactly down to display codes."""
from assemble import *
from nine import base,prev,tool,tail
def from_old(first,stop):
    assert sha(base)==prev['sha256']
    filename=Path('Masters',f'Preserve{first:04d}-{stop-1:04d}.mp4')
    settings=['-map','0:v:0','-map_chapters','-1','-map_metadata','-1','-video_track_timescale','15360','-movie_timescale','15360','-movflags','+faststart','-an','-n',str(filename)]
    if first==2533:
        assert stop==2542
        a=read('Evidence/NineSettings.json')
        cmd=[*tool,*a['cmd'],*settings]
        if not filename.exists():sp.run(cmd,input=tail(),check=True)
    else:
        cmd=[*tool,'-ss',str(first/30),'-i',str(base),'-c:v','copy','-frames:v',str(stop-first),*settings]
        if not filename.exists():sp.run(cmd,check=True)
    planes=prev['yuv'][first:stop];rgb=prev['check']['decoded_srgb'][first:stop]
    v,y=parse(filename)
    assert planes==y,(len(planes),len(y),[i+first for i,(a,b)in enumerate(zip(planes,y)) if a!=b][:5])
    if first!=2533:assert v==prev['vcl'][first:stop],first
    data=movie_data(filename,stop-first)
    assert data['decoded_srgb']==rgb
    rec=dict(first=first,stop=stop,movie=filename.as_posix(),sha256=sha(filename),source=base.as_posix(),source_sha256=prev['sha256'],command=cmd,streamcopy=first!=2533,
        slices_preserved=v==prev['vcl'][first:stop],decoded_yuv_same=True,decoded_srgb_same=True,vcl=v,planes=y,srgb=rgb)
    write(rec,'Preserve'+str(first))
    print(first,stop,'VCL',rec['slices_preserved'],'planes + SRGB OK',filename.stat().st_size,flush=True)
    return filename,sha(filename),v,y,rgb
def preserved(first,stop):
    a=read('Evidence/Exact2533.json' if first==2533 else f'Evidence/Preserve{first}.json')
    if first==2533:
        assert a['slices_per_frame']==136 and a['combined_verified']==71 and a['profile']==100
        assert a['joined_to']==sha(media('RivenEnd'))
    assert a['stop']==stop and a['source_sha256']==prev['sha256']
    assert a['planes']==prev['yuv'][first:stop] and a['srgb']==prev['check']['decoded_srgb'][first:stop]
    if first!=2533:assert a['vcl']==prev['vcl'][first:stop]
    return Path(a['movie']),a['sha256'],a['vcl'],a['planes'],a['srgb']
if __name__=='__main__':
    for s in sys.argv[1:]:
        first,stop=map(int,s.split('-'))
        from_old(first,stop)
