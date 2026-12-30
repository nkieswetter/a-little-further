"""The same eye. Hold the first focus, breathe, leave the bench behind."""
from december17 import *
def exposure(t,options):
    t,tap=time_at(t,options,2542)
    loss=options.get('plain',False)
    (v,f),body=carried(t,loss)
    # The old camera, translated bodily onto a level truck.
    h=ease(2557.,2627.,t)
    centre=arr([-2.665,.656,-1.638])+arr([-.497,-.194,.359])*h
    target=arr([-.966,.091,-2.128])+arr([.036,-.049,.272])*h
    width=1.254922+.591*h
    radius=.015054-.0081*h
    eye,vp=lens(centre+body-ORIGIN,target+body-ORIGIN,width,radius,tap,SIZE,.0,.00047,104.,Y)
    (air,tri),flag=pennant(t,False)
    v,f=stack([(v,f),flag])
    return v,f,air,tri,np.r_[t,body,centre,target,width,radius],eye,vp,SUN,(1. if loss else t)
def annotate(t,j,case,pose,eye,vp,light,window_x,v,f,cloth,cf,view):
    body=pose[1:4]
    points=body+np.vstack([EYE,ANCHOR,TANG,[-.863,.084,-1.881],[-.863,.008,-1.895],[-.863,.047,-1.799]])
    return dict(global_t=float(pose[0]),shoe_world=points.tolist(),shoe_px=project_all(pt(points),vp).tolist(),
        lens_mount=pose[4:].tolist(),focus_m=float(np.linalg.norm(pose[4:7]-pose[7:10])),truck=body.tolist())

