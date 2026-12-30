"""Final edit in 05. Local substitute for F1255–1286. Reuse the whole
verified open and every VCL access unit from F1287 to F1860 verbatim."""
from assemble import *
def cut():
    plan=read('Studio/join.json')
    full=read('Evidence/Checkpoint.json');old=read('Evidence/Clean.json')
    book=read('Evidence/Register.json')
    assert plan['tags']==['LightJoin','PairFlight','InkRail','HighGrass','BarleyMain']
    assert book['checkpoint']==sha('Delivery/Review/01_Opening.mp4')==full['sha256']
    h=read('Evidence/Kept1287.json')
    k=Path(h['retained'])
    prefix=Path(book['prefix'])
    assert sha(prefix)==book['prefix_sha256']==plan['preserve']
    assert sha(k)==h['sha256']
    assert sha(Path('..')/plan['previous']/'Edits'/plan['prior_revision']/'project.lock.json')==plan['prior_lock']
    start=plan['first'];end=plan['stop'];key=start+32
    assert start==1255 and end==1861 and key==1287
    parts=[];cuts=[];trim=[]
    cursor=start
    for tag in plan['tags']:
        rec=read('Evidence/'+tag+'-receipt.json')
        movie=media(tag)
        m=read('Evidence/'+tag+'-movie.json')
        joined=read('Evidence/'+tag+'-joins.json')
        assert rec['lock']==sha(Path('Edits',rec['edit'],'project.lock.json'))
        assert rec['sha256']==sha(movie)==m['sha256']==joined['sha256']
        first=rec['first'];stop=rec['stop'];skip=cursor-first
        assert rec['taps']==48 and rec['exposures']==48*(stop-first)
        if tag=='PairFlight':
            assert skip==32 and h['sha256_original']==rec['sha256']
            assert h['slices']==joined['vcl'][skip:]
            assert h['yuv']==joined['framehash'][skip:]
            assert h['check']['decoded_srgb']==m['decoded_srgb'][skip:]
            parts.append((k,h['sha256'],h['slices'],h['yuv'],h['check']['decoded_srgb']))
        else:
            assert not skip
            parts.append((movie,rec['sha256'],joined['vcl'],joined['framehash'],m['decoded_srgb']))
        cuts.append([tag,rec['edit'],cursor,stop,rec['lock']])
        trim.append(dict(tag=tag,start=first,source_stop=stop,unused_before=skip,used=stop-cursor))
        cursor=stop
    assert cursor==end
    take=gather(Path('Masters','05_The_Second_Shadow_Final.mp4'),parts,'CleanRiver')
    assert take[2][32:]==old['vcl'][32:]
    assert take[3][32:]==old['yuv'][32:]
    assert take[4][32:]==old['check']['decoded_srgb'][32:]
    movie=gather(Path('Delivery/Waterline/01_Opening.mp4'),[(prefix,plan['preserve'],full['vcl'][:start],full['yuv'][:start],full['check']['decoded_srgb'][:start]),take],'CheckpointRiver')
    assert movie[2][key:]==full['vcl'][key:] and movie[3][key:]==full['yuv'][key:] and movie[4][key:]==full['check']['decoded_srgb'][key:]
    assert movie[3][:start]==full['yuv'][:start] and movie[2][:start]==full['vcl'][:start]
    assert sha(prefix)==plan['preserve']
    write(dict(first=start,stop=end,ranges=cuts,trim=trim,samples=48*(end-start),prefix=str(prefix),prefix_sha256=sha(prefix),new_master=take[1],checkpoint=movie[1],cumulative=end/30,kept_from=key,from_prior=full['sha256']),'RegisterRiver')
    print('Checked new light and untouched pictures',end,movie[1])
if __name__=='__main__':cut()
