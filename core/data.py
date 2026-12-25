from dataclasses import dataclass
import numpy as np
import csv, re
from pathlib import Path

NAMES = ['Open position loop','Close position loop','Sensitivity position loop','Open current loop','Close current loop','Sensitivity current loop','Mechanical CL position','Stiffness']
@dataclass
class FRF:
    name: str
    f: np.ndarray
    h: np.ndarray
    unit: str = 'dB'
    @property
    def gain(self):
        with np.errstate(divide='ignore',invalid='ignore'): return 20*np.log10(np.abs(self.h))
    @property
    def phase(self): return np.angle(self.h,deg=True)

@dataclass
class Dataset:
    channels: dict
    config: str
    registers: str
    encoding: str
    warnings: list

def headers():
    return ['Frequency_Hz']+[s for i in range(1,17) for s in (f'Gain_{i:02d}_dB',f'Phase_{i:02d}_deg')]

def load(path):
    raw=Path(path).read_bytes()
    for enc in (['utf-16'] if raw.startswith((b'\xff\xfe',b'\xfe\xff')) else ['utf-8-sig','gb18030','cp1252','latin1']):
        try: txt=raw.decode(enc); break
        except UnicodeError: pass
    lines=txt.splitlines(); config=''; registers=''; warnings=[]
    if Path(path).suffix.lower()=='.csv': start=0; end=len(lines)
    else:
        start=next((i for i,l in enumerate(lines) if l.strip().lower()=='[data]'),None)
        if start is None: raise ValueError('Missing [DATA] section')
        end=next((i for i in range(start+1,len(lines)) if lines[i].strip().lower()=='[registers]'),len(lines))
        config='\n'.join(lines[:start]); registers='\n'.join(lines[end:]); start+=1
        if end==len(lines): warnings.append('Missing [Registers]; reading to EOF')
    rows=[]; header_seen=False
    for i in range(start,end):
        if not lines[i].strip(): continue
        row=next(csv.reader([lines[i]]))
        if not header_seen and row[0].strip().lower().startswith('frequency'):
            header_seen=True
            if len(row)!=33: raise ValueError(f'Header line {i+1}: expected 33 columns')
            continue
        if len(row)!=33: raise ValueError(f'Line {i+1}: expected 33 columns, got {len(row)}')
        try: rows.append([float(x) for x in row])
        except ValueError as e: raise ValueError(f'Non-numeric value at line {i+1}') from e
    a=np.asarray(rows,float)
    if a.ndim!=2 or len(a)<2: raise ValueError('At least two frequency rows required')
    if not np.isfinite(a).all() or np.any(a[:,0]<=0): raise ValueError('Nonfinite data or nonpositive frequency')
    if np.any(np.diff(a[:,0])<=0): raise ValueError('Frequency must be strictly increasing; no silent sorting or dropping')
    names={int(m[0]):m[1].strip() for m in re.findall(r'^\s*(\d+)_Transfer function name\s*,([^\r\n]+)',config,re.M|re.I)}
    channels={}
    for i in range(1,17):
        name=names.get(i,NAMES[(i-1)//2]+(' filtered' if i%2 else ''))
        unit='dB m/A' if i in (13,14) else 'dB N/m' if i in (15,16) else 'dB'
        h=10**(a[:,2*i-1]/20)*np.exp(1j*np.deg2rad(a[:,2*i]))
        channels[i]=FRF(name,a[:,0].copy(),h,unit)
    ds=Dataset(channels,config,registers,enc,warnings); ds.original=a
    return ds

def export(ds,path):
    with open(path,'w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f); w.writerow(headers()); w.writerows(ds.original)

def math_frf(a,b,op):
    if b is not None and not np.array_equal(a.f,b.f): raise ValueError('Frequency grids differ; no implicit interpolation')
    x=a.h; y=b.h if b else None
    with np.errstate(divide='ignore',invalid='ignore'):
        h={'multiply':lambda:x*y,'divide':lambda:x/y,'add':lambda:x+y,'subtract':lambda:x-y,'inverse':lambda:1/x,'closed':lambda:x/(1+x),'sensitivity':lambda:1/(1+x)}[op]()
    if not np.isfinite(h).all(): raise ValueError('Undefined or nonfinite result (e.g. zero denominator)')
    return FRF(f'{a.name} {op} {b.name if b else ""}',a.f,h,'dB (derived; verify units)')
