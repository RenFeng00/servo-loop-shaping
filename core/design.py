import numpy as np
from scipy.signal import bilinear, freqz
from dataclasses import dataclass


@dataclass
class Filter:
    kind: str='Notch'
    frequency: float=100
    width: float=20
    depth: float=20
    q: float=0.7071067811865476
    enabled: bool=True
    design_origin: str=""
    def coefficients(self,fs):
        if not np.isfinite([fs,self.frequency,self.width,self.depth,self.q]).all() or not 0<self.frequency<fs/2: raise ValueError('Filter frequency must be between 0 and Nyquist')
        w=2*fs*np.tan(np.pi*self.frequency/fs)
        if self.kind in ('Notch','Anti-notch'):
            if self.width<=0 or self.depth<0: raise ValueError('Positive nominal width and nonnegative depth required')
            p=self.width/(2*self.frequency); z=p*10**((self.depth if self.kind=='Anti-notch' else -self.depth)/20)
            num=[1,2*z*w,w*w]; den=[1,2*p*w,w*w]
        elif self.kind=='Low-pass':
            if self.q<=0: raise ValueError('Q must be positive')
            num=[w*w]; den=[1,w/self.q,w*w]
        else: raise ValueError('Unknown filter type')
        return bilinear(num,den,fs=fs)
    def response(self,f,fs):
        b,a=self.coefficients(fs); return freqz(b,a,worN=f,fs=fs)[1]

def pid(f,fs,kp,ki,kd,fd):
    if not np.isfinite([fs,kp,ki,kd,fd]).all() or fs<=0 or (kd!=0 and not 0<=fd<fs/2): raise ValueError('Invalid PID parameters or derivative frequency')
    # Tustin substitution; derivative roll-off prewarp is not applied to PID.
    z=np.exp(-2j*np.pi*f/fs); s=2*fs*(1-z)/(1+z)
    h=np.full(f.shape,kp,dtype=complex)
    if ki: h+=ki/s
    if kd: h+=kd*s if fd==0 else kd*s/(1+s/(2*np.pi*fd))
    return h

def predict(f,h,fs,filters,mode='Filter only',old=None,new=None,scale=1):
    if fs<=0 or np.any(f>=fs/2): raise ValueError('Prediction requires all measured frequencies strictly below execution Nyquist; choose valid sample rate or crop input')
    F=np.ones_like(h,dtype=complex)
    for item in filters:
        if item.enabled: F*=item.response(f,fs)
    if mode=='Replace PID':
        if old is None or new is None or np.any(np.abs(old)<1e-15): raise ValueError('Original PID is zero/unknown; cannot replace')
        h=h*new/old
    elif mode in ('Plant + PID','Add PID cascade'): h=h*new
    elif mode=='Gain scaling': h=h*scale
    L=h*F
    with np.errstate(divide='ignore',invalid='ignore'): T=L/(1+L); S=1/(1+L)
    if not all(np.isfinite(x).all() for x in (L,T,S)): raise ValueError('Singular loop prediction')
    return L,T,S,F
