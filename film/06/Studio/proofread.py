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
def write(data,name):
    p=Path('Evidence',name+'.json')
    if p.exists():assert read(p)==json.loads(json.dumps(data))
    else:p.write_text(json.dumps(data,indent=1),encoding='utf8')

