"""R01. Conform locked and newly approved media exactly once."""
from spans import *
from collections import OrderedDict
def decisions():
    return [(0,648,None),(648,855,'Rag'),(855,887,'Hitch'),(887,919,None),(919,1255,'Reach'),
        (1255,1287,'Waterline'),(1287,1406,'Pinions'),(1406,1741,None),(1741,1773,'Golden'),(1773,1833,'Notch'),(1833,1861,'Golden'),
        (1861,2122,None),(2122,2194,'December'),(2194,2471,'Slope'),(2471,2533,'RivenEnd'),(2533,2542,None)]
def approved(tag,first,stop):
    p=Path('Evidence')
    rec=read(p/(tag+'-receipt.json'))
    coded=read(p/(tag+'-joins.json'));display=read(p/(tag+'-movie.json'))
    assert rec['sha256']==coded['sha256']==display['sha256']
    assert sha(Path('Edits')/rec['edit']/'project.lock.json')==rec['lock']
    assert (rec['first'],rec['stop'])==(first,stop)
    assert rec['taps']==48 and rec['exposures']==(stop-first)*48
    return (media(tag),rec['sha256'],coded['vcl'],coded['framehash'],display['decoded_srgb']),rec
def doublecheck():
    assert sha(base)==prev['sha256']
    # Check that the prior checkpoints and the material to be copied
    # still have the hashes verified at conform.
    assert prev['check']['frames']==2542
    pieces=[]
    new=[];same=[];records=[];sums=[]
    settings=read('Studio/join.json')
    cut=decisions()
    for first,stop,tag in cut:
        assert len(new)+len(same)==first
        if tag:
            if tag=='Golden':
                _,z=approved(tag,1741,1861)
                part=read(f'Evidence/Hazel{first}.json')
                assert part['first']==first and part['stop']==stop and part['source_hash']==z['sha256']
                block=Path(part['movie']),part['sha256'],part['vcl'],part['planes'],part['srgb']
                assert sha(block[0])==block[1] and stop-first==len(block[2])
            else:
                block,z=approved(tag,first,stop)
            current=next((r for r in records if r['tag']==tag),None)
            if not current:
                current=dict(tag=tag,revision=z['edit'],first=first,last=stop-1,kit=z['kit'],lock=z['lock'],
                            samples=0,rendered_exposures=z['exposures'],source=z['file'],source_sha=z['sha256'],units=z['parts'],used=[])
                records.append(current)
            current['last']=stop-1
            current['samples']+=48*(stop-first)
            current['used'].append([first,stop-1])
            new.extend(range(first,stop))
        else:
            block=preserved(first,stop)
            same.extend(range(first,stop))
        assert len(block[3])==stop-first
        sums.append(dict(part=tag or ('exact tail' if first==2533 else 'copy'),first=first,last=stop-1,
                         movie=str(block[0]),hash=block[1]))
        pieces.append(block)
    assert read('Evidence/Notch-versus.json')['present']==2880
    assert [z['tag'] for z in records]==settings['tags']
    assert len(new)==1257 and len(same)==1285 and sum(a['samples']for a in records)==60336
    return pieces,new,same,records,sums
def deliver():
    pieces,new,same,records,sums=doublecheck()
    path=Path('Delivery/Review/01_Opening.mp4')
    p,ident,encoded,planes,display=gather(path,pieces,'Checkpoint')
    old_display=prev['check']['decoded_srgb']
    assert len(planes)==len(display)==2542 and len(encoded)==2533+9*136
    assert encoded[2533:]==read('Evidence/Exact2533.json')['vcl']
    assert all(planes[j]==prev['yuv'][j] and display[j]==old_display[j] for j in same)
    assert all(encoded[j]==prev['vcl'][j] for j in same if j<2533)
    assert len(set(r['kit']for r in records))==1
    summary=read('Evidence/Checkpoint.json')
    assert summary['check']['frames']==2542
    assert summary['check']['all_exact_pts']
    assert sha(path)==ident and ident!=prev['sha256']
    assert sha(base)==prev['sha256']
    values=np.array(summary['display_mean'])
    print('final nine display codes mean',values[2533:].tolist())
    assert values[2532]>30. and max(values[2533:])<15.
    markers=[647,648,744,854,855,886,887,918,919,951,1068,1147,1154,1175,1211,1254,1255,1286,1287,1313,1323,1405,1406,1740,1741,1765,1772,1773,1795,1800,1801,1832,1833,1860,1861,2121,2122,2162,2193,2194,2232,2253,2310,2361,2362,2466,2467,2470,2471,2472,2532,2533,2541]
    landmarks={str(j):dict(mean=values[j],plane=planes[j],display=display[j],same_prior=planes[j]==prev['yuv'][j],from_previous_l1=summary['check']['successive_frame_mae'][j-1])for j in markers}
    stasis=summary['check']['successive_frame_mae'][2512:2532]
    print('last hold',len(stasis),round(max(stasis),4),'L1 at arrest',landmarks['2472']['from_previous_l1'])
    report=dict(review=str(p.resolve()),sha256=ident,media_size=p.stat().st_size,previous=str(base.resolve()),previous_sha=prev['sha256'],
       lit_count=2533,count=2542,score_offset=19,fps=30,seconds=2542/30,sound=False,
       decisions=sums,produced=records,filmsamples=60336,from_source=len(same),prior_decoded_planes_verified=len(same),
       copied_coded_pictures=1276,independent_high_profile_exact_420=9,tail_slices_per_picture=136,
       unchanged_prefix=648,all_rendered=len(new),identical_yuv_across_rerendered=[int(i)for i in new if planes[i]==prev['yuv'][i]],
       events=landmarks,hold_l1=stasis)
    write(report,'PictureLock')
    print('PictureLock',ident,'unchanged yuv among new',report['identical_yuv_across_rerendered'])
if __name__=='__main__':deliver()
