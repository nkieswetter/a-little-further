"""Height and density of a strip along the visible reach. The reflected
ray samples this companion chart at the water clock. All coordinates in
metres in the original field book. See catchment.py for the banks."""
from eyot import *
import sys
from pathlib import Path
from PIL import Image
def write(folder):
    folder=Path(folder)
    dest=folder/'Current.png'
    assert not dest.exists() and not (folder/'project.lock.json').is_file()
    plants=np.load(folder/'Alder.npy')
    atlas=np.empty((2048,4096,4),'u1')
    with Image.open(folder/'Mead.png') as plate:atlas[:,:3072]=np.asarray(plate)
    for start in range(0,2048,64):
        x,z=np.meshgrid((np.arange(1024)+.5)*.125-88.,(np.arange(start,start+64)+.5)*.125-116.)
        h=land(x,z)
        peak=np.zeros_like(h);bottom=peak.copy();packet=peak.copy()
        for xx,zz,y,w,k,seed in plants:
            if zz<z[0,0]-10 or zz>z[-1,0]+10 or xx<-98. or xx>49.:continue
            # Layers are a proxy for the real branchwork. Never draw the
            # chart itself. A gap below the leaves lets light under a limb.
            u=x-xx;v=z-zz
            if k==2:u-=np.sign(-23.-xx)*y*.122
            top=land(xx,zz)
            for j in range(7):
                a=j*2.40+31.*seed
                r=(.37+.56*abs(np.sin(7.*seed+a*3.1)))
                dx0=u-np.cos(a)*w*r;dz0=v-np.sin(a)*w*r
                e=(dx0*dx0+1.137*dz0*dz0)/((.231+.143*np.sin(j+13.*seed))*w*w)+.219*np.cos(7.*u-4.*v)+.21*np.sin(10.*v+.29*u)
                mask=e<1.
                rise=np.sqrt(np.maximum(0.,1.-e))
                height=top+y*(.51+.419*rise+.093*np.sin(21.*seed+j))
                sel=mask&(height>peak)
                peak[sel]=height[sel];bottom[sel]=(top+y*(.45-.164*rise+.093*np.sin(21.*seed+j)))[sel]
                packet[sel]=np.clip(.392+.432*rise[sel]+.192*np.cos(13.*u[sel]+j),.0,1.)
            if k>0:
                for m in (.0,.26,.64,.95):
                    core=xx+np.sign(-23.-xx)*y*.122*m
                    f=(x-core)**2+(z-zz)**2<(y*(.075+.022*np.sin(seed*31.)))**2
                    bottom[f]=.0;peak[f]=np.maximum(peak[f],top+y*(.286+.269*m));packet[f]=np.maximum(.86,packet[f])
        a=np.stack([(h+6.)/18.,peak/20.,bottom/20.,packet],2)
        atlas[start:start+64,3072:]=np.rint(255.*np.clip(a,.0,1.)).astype('u1')
    Image.fromarray(atlas).save(dest,compress_level=3)
    print(dest.stat().st_size)
if __name__=='__main__':write(sys.argv[1])
