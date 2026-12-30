"""Independent evidence from actual rendered vertices, timed encodes and recorded camera matrices.
All paths refer to unmodified managed output. This utility never imports projects or renders."""
import sys,json,hashlib,subprocess as sp
from pathlib import Path
import numpy as np
from PIL import Image
import imageio_ffmpeg as ff
from math import atan2,sin,cos,hypot,asin,pi
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def root(tag):return Path('Renders',tag)
def units(tag):
    """Use the manager's admitted chapter history. A stopped trial is not a unit."""
    folder=root(tag);a=read(folder/'complete.json')
    chain=sorted((folder/'sealed').glob('*.json'))
    assert len(chain)==a['chapters']
    prev=None;first=a['first']
    for j,name in enumerate(chain):
        meta=read(name);q=meta['record']
        if prev:assert q['parent']==prev
        assert q['kit']==a['kit'] and q['lock']==a['lock'] and q['states']==a['states']
        path=folder/q['path']/'run'
        assert path.resolve().is_relative_to(folder.resolve())
        assert q['first']==first and first<q['stop']<=a['stop']
        assert sha(path/'run.json')==q['files']['run.json']
        first=q['stop'];prev=meta['sha256']
        yield path,q
    assert prev==a['chain'] and first==a['stop']
def extract(tag):
    folder=root(tag)
    a=read(folder/'complete.json')
    assert a['job'] in ('section','clean','still','proof') and a['kit'].startswith('c0c180b832899fb')
    logs=[]
    for path,chapter in units(tag):
        r=read(path/'run.json')
        assert r['frames'] and r['error']=='GL_NO_ERROR'
        assert (r['first'],r['completed_until'])==(chapter['first'],chapter['stop'])
        logs.append((r['first'],path,r))
    logs.sort(key=lambda t:t[0])
    start=a['first'];samples=[];native={};pictures=[];pp=[]
    for i,d,r in logs:
        assert r['lock']==a['lock'] and r['kit']==a['kit']
        assert start==i,(i,start)
        if pp:assert (pp[0]['die'],pp[0]['ground_hash'],pp[0]['active'])==(r['die'],r['ground_hash'],r['active'])
        assert r['bindings']['surface']=={'die':7,'depth':5}
        assert r['calls']['shadow']==len(r['samples'])==r['calls']['metal']==r['calls']['resolve']
        for f in r['frames']:
            if f['case']!='both':continue
            k=f['frame']
            assert k==start
            pictures.append(f)
            name=d/f'both_{k:03d}.png'
            if name.exists():
                x=Image.open(name).convert('RGB')
                assert hashlib.sha256(x.tobytes()).hexdigest()==f['rgb']
                native[k]=name
            start+=1
        samples.extend([v for v in r['samples'] if v['case']=='both'])
        pp.append(r)
    assert start==a['stop'] and pictures
    return a,samples,native,pictures,pp
def cameras(tag):
    a,s,n,f,pp=extract(tag)
    data=dict(source=tag,project=a['lock'],kit=a['kit'],gpu=a['device'],from_frame=a['first'],until=a['stop'],views=len(s),occupancy=pp[0]['triangles'],plate_count=len(f),native=list(n))
    data.update(observations=a['observation'],process_seconds=a['process_seconds'],build_seconds=sum(t['build_ms'] for t in f)/1000.,native_seconds=sum(t['wall_ms'] for t in f)/1000.)
    for k in ['gap_mm','peel_mm','wood_floor','bore_margin','guide_margin','throat_mm','root_mm','post_mm','leader_floor','travel','slack_sag']:
        if k in s[0]:
            vals=[v[k] for v in s]; data[k]=[min(vals),max(vals)]
    if 'bore_margin' in s[0]:
        assert min(min(v[k] for k in ('bore_margin','guide_margin','throat_mm','wood_floor','leader_floor')) for v in s)>=-.0002
    if 'root_mm' in s[0]:
        assert all(min(v['root_mm'],v['post_mm'])>.04 for v in s)
    byframe={}
    for v in s:
        byframe.setdefault(round(v['t']),[]).append(v)
    settled=[g for i,g in byframe.items() if i>=78]
    def camera_id(g):
        return np.array([[*v['eye'],*np.array(v['vp']).ravel(),*v['key'],v['window']] for v in g])
    def maxerr(values):return float(max(np.abs(values),default=0))
    if settled:
        ref=camera_id(settled[-1])
        data['rig_stability_over_lock']=maxerr([np.max(abs(camera_id(g)-ref)) for g in settled if len(g)==len(ref)])
    d_mm=[np.linalg.norm(v['bottom'][:2]-np.array(v['nose'][:2]))-.50 for v in s]
    data['actual_radius_error_mm']=maxerr(d_mm)
    data['analytic_gap_vs_lowest_vertex_mm']=maxerr([v['gap_mm']-(v['nose'][1]-.50) for v in s])
    seat=[v['gap_mm'] for v in s if round(v['t'])<=95]
    data['contact_max_through_F095_mm']=maxerr(seat)
    ground=np.array([0.,14.,0.]);G=np.array([-31.,27.,0.])
    rods=[];joint=[];fee=[]
    D=[]
    for v in s:
        j=np.array(v['hinge']);e=np.array(v['lug']);t=np.array(v['nose']);free=np.array(v['silk_end'])
        rods.extend((np.linalg.norm(j-ground)-34.,np.linalg.norm(t-j)-39.))
        A,B=v['angle']
        joint.append(np.linalg.norm(e-j-np.array([6.6*cos(B)-7.25*sin(B),6.6*sin(B)+7.25*cos(B),0.])))
        drive=np.array(v.get('entry',v['lug']))
        fee.append(np.linalg.norm(drive-free))
        D.append(np.linalg.norm(G-drive))
    data['length_residual_mm']=maxerr(rods)
    data['horn_mount_residual_mm']=maxerr(joint)
    data["entry_to_working_end_mm" if "entry" in s[0] else "eye_to_working_end_mm"]=[min(fee),max(fee)]
    data['chord_mm']=[min(D),max(D)]
    if 'entry' in s[0]:
        sent=[float(v['travel']) for v in s]
        seat_move=[float(v['flex'])*.095 for v in s]
        pocket=[(d/2)*(np.hypot(1,x)+np.arcsinh(x)/x-2) if x>.0000001 else 0. for d,x in [(d,4.*v['slack_sag']/d) for v,d in zip(s,D)]]
        spent=np.array(sent)+D+np.array(pocket)-seat_move
        # In the connected plan, each millimetre of incoming travel is accounted for
        # by the residual arc length, compressive seating and joint shortening.
        if max(fee)<.00001:
            data["pull_balance_range_mm"]=float(np.ptp(spent))
            assert np.ptp(spent)<2e-6,np.ptp(spent)
        else:
            data["free_tail_standoff_mm"]=[min(fee),max(fee)]
            assert min(fee)>2.
    # Stroke and window positions remain in the actual pose.
    data['timings']={}
    for i,g in byframe.items():
        weights=[pp[0]['weights'][v['j']] for v in g]
        def mean(k):return np.average([o[k] for o in g],axis=0,weights=weights)
        data['timings'][i]=dict(gap=float(mean('gap_mm')),load=float(mean('load')),take=float(mean('travel')),bed=float(mean('flex')),bend=float(mean('slack_sag')),strand=float(mean('peel_mm')) if 'peel_mm' in g[0] else None,tip_xy=mean('tip_px').tolist(),trace_xy=mean('trace_px').tolist(),horn_xy=mean('lug_px').tolist(),air_px=float(mean('trace_px')[1]-mean('tip_px')[1]),point_x_mm=float(mean('nose')[0]),peel_px=float(mean('paper_px')[1]-mean('fibre_px')[1]))
        if 'entry' in g[0]:
            data['timings'][i].update({k:mean(k).tolist() for k in ('entry','silk_end')})
        if 'cast_px' in g[0]:
            data['timings'][i].update({k:mean(k).tolist() for k in ('cast_px','fibre_px','paper_px','pivot_px','end_px','guide_px','hinge','angle','nose','witness','lug')})
    if 'bore_margin' in s[0] and a['first']<=95:
        assert data['contact_max_through_F095_mm']<2e-5
    return data
def matching(anchor,remote,kind):
    a,s,_,f,p=extract(anchor)
    b,t,_,g,q=extract(remote)
    assert a['lock']==b['lock']
    assert p[0]['ground_hash']==q[0]['ground_hash'] and p[0]['die']==q[0]['die']
    assert p[0]['programs']==q[0]['programs']
    core=['t','j','key','window','travel','indices','sheets']
    fields=core+(['pose','vertices','veil','angle','load','gap_mm'] if kind=='view' else ['eye','vp'])
    look={r['t']:r for r in s}
    matches=0;bad={}
    for r in t:
        prev=look[r['t']]
        for k in fields:
            if r[k]!=prev[k]:bad[k]=bad.get(k,0)+1
        matches+=1
    assert not bad,bad
    obj=dict(a=anchor,b=remote,kind=kind,fields=fields,taps=matches,first=b['first'],stop=b['stop'],shader=p[0]['programs']['surface']['sha'],ground=p[0]['ground_hash'],ink=p[0]['die'])
    if kind=='free':
        after=[v for v in t if 85<=v['t']<=119]
        obj.update(free_air=max(abs(v['gap_mm']) for v in t),identifiable_meshes=len({v['vertices'] for v in after}),released_travel_mm=float(np.linalg.norm(np.subtract(after[0]['silk_end'],after[-1]['silk_end']))),unloaded_joint_change_mm=float(np.ptp([v['hinge'] for v in t],axis=0).max()))
        assert obj['free_air']<2e-5 and obj['released_travel_mm']>.1 and obj['identifiable_meshes']>2
    return obj
def write(data,name):
    p=Path('Evidence',name+'.json')
    if p.exists():assert read(p)==json.loads(json.dumps(data))
    else:p.write_text(json.dumps(data,indent=1),encoding='utf8')
if __name__=='__main__':
    for tag in sys.argv[1:]:
        x=cameras(tag);write(x,tag+'-geometry')
        print(tag,{k:v for k,v in x.items() if k in ['native_seconds','gap_mm','peel_mm','rig_stability_over_lock','contact_max_through_F095_mm','actual_radius_error_mm','bore_margin','guide_margin','throat_mm']})
        for f in (0,25,35,65,95,96,102,110,117,135,149):
            if f in x['timings']:
                r=x['timings'][f]
                print(f,*(round(r[k],4) for k in ('gap','air_px','peel_px','take')),round(r['tip_xy'][0],1))
