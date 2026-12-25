import numpy as np

def crossings(f,y,target):
    """Actual sign changes, with exact-zero plateaus counted once, no tangent hits."""
    f=np.asarray(f); v=np.asarray(y)-target; out=[]
    valid=np.flatnonzero(np.isfinite(v)&(v!=0))
    left,right=valid[:-1],valid[1:]
    changes=np.sign(v[left])!=np.sign(v[right])
    for i,j in zip(left[changes],right[changes]):
        if not np.isfinite(v[i:j+1]).all(): continue
        if j>i+1:
            k=i+1; x=f[k]; t=0.; idx=k
        else:
            idx=i; t=-v[i]/(v[j]-v[i]); x=np.exp(np.log(f[i])+t*np.log(f[j]/f[i]))
        out.append((x,idx,t,'up' if v[j]>v[i] else 'down'))
    return out

def analyze(f,h,kind,reference=0):
    with np.errstate(divide='ignore',invalid='ignore'): g=20*np.log10(abs(h))
    p=np.rad2deg(np.unwrap(np.angle(h))); result={'gain_cross':[],'phase_cross':[],'bw':None,'peak':None,'distance':None,'ms':None,'phase':p,'gain':g}
    if kind=='open':
        for x,i,t,d in crossings(f,g,0):
            ph=p[i]+t*(p[i+1]-p[i]); pm=(ph+360)%360-180
            result['gain_cross'].append((x,pm,d,ph))
        # Negative-real-axis crossing independent of phase branch. Interpolate
        # locally in unwrapped phase and log frequency, not raw wrapped angles.
        for n in range(int(np.ceil((p.min()-180)/360)),int(np.floor((p.max()-180)/360))+1):
            target=180+360*n
            for x,i,t,d in crossings(f,p,target): result['phase_cross'].append((x,-(g[i]+t*(g[i+1]-g[i])),d,target))
        result['phase_cross'].sort(); dist=abs(1+h); i=np.argmin(dist); result['distance']=(f[i],dist[i]); result['ms']=np.inf if dist[i]==0 else 1/dist[i]
    elif kind=='closed':
        c=[x for x,i,t,d in crossings(f,g,reference-3.01029995664) if d=='down']; result['bw']=c[0] if c else None
    if kind in ('closed','sensitivity'):
        i=np.argmax(g); result['peak']=(f[i],g[i])
    return result

def primary(cross):
    return min(cross,key=lambda a:abs(a[1]),default=None)
