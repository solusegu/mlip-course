"""A short classical simulation of liquid water, for the cover picture only.

125 flexible TIP3P-like molecules, 300 K, 3.7 ps, 0.5 fs steps. It is a classical model, not an MLIP. Prints checks on the
liquid structure and writes cover_frame.json (box and positions). The published picture uses compute/cover_water.json, which
also stores the central molecule and the view; a new run gives a different frame, so choose those again before replacing it.

Run: python3 compute/cover_water.py      (about 45 s)
"""
import json
import numpy as np
from scipy.special import erfc
rng=np.random.default_rng(4); n=5; N=n**3; L=(N*18.015/6.02214076e23/0.997)**(1/3)*1e8
r0=.9572; a=np.radians(104.52/2); w=np.array([[0,0,0],[0,r0*np.cos(a),r0*np.sin(a)],[0,r0*np.cos(a),-r0*np.sin(a)]]); h0=2*r0*np.sin(a)
p=np.empty((N,3,3)); c=np.stack(np.meshgrid(*[np.arange(n)]*3,indexing='ij'),-1).reshape(-1,3)
for m in range(N):
    q,_=np.linalg.qr(rng.normal(size=(3,3))); q*=np.sign(np.linalg.det(q)); p[m]=w@q.T+(c[m]+.5)*L/n+rng.normal(size=3)*.1
ke=14.399645; qs=np.array([-.834,.417,.417]); QQ=ke*np.outer(qs,qs); eps=.1521*.0433641; sig=3.1507; rc=L/2-.05; al=.2; kc=.0433641
m_=np.array([15.999,1.008,1.008])[None,:,None]; ACC=.00964853; kB=8.617333e-5; iu,ju=np.triu_indices(N,1)
fs=lambda r:erfc(al*r)/r**2+2*al/np.sqrt(np.pi)*np.exp(-(al*r)**2)/r; frc=fs(rc)
def force(p):
    d=p[iu,0]-p[ju,0]; sh=L*np.round(d/L); keep=((d-sh)**2).sum(1)<(rc+1.2)**2; i=iu[keep]; j=ju[keep]; sh=sh[keep]
    D=p[i][:,:,None]-p[j][:,None,:]-sh[:,None,None]; r=np.sqrt((D**2).sum(-1)); f=np.where(r<rc,QQ*(fs(r)-frc),0)/r
    s6=(sig/r[:,0,0])**6; f[:,0,0]+=np.where(r[:,0,0]<rc,24*eps*(2*s6*s6-s6)/r[:,0,0]**2,0)
    f=np.clip(f,-8,8)[...,None]*D; F=np.zeros_like(p); np.add.at(F,i,f.sum(2)); np.add.at(F,j,-f.sum(1))
    for x,y,k,l in ((0,1,450*2*kc,r0),(0,2,450*2*kc,r0),(1,2,70*2*kc,h0)):
        b=p[:,x]-p[:,y]; R=np.linalg.norm(b,axis=1)[:,None]; g=-k*(R-l)*b/R; F[:,x]+=g; F[:,y]-=g
    return F
for _ in range(150):
    F=force(p); p+=np.clip(.004*F,-.05,.05)
v=rng.normal(size=p.shape)*np.sqrt(kB*300*ACC/m_); dt=.5; g=.01; F=force(p); s=0; T=[]; h=[]
while s<7400:
    v+=.5*dt*F/m_*ACC; p+=.5*dt*v; c1=np.exp(-g*dt); v=c1*v+np.sqrt((1-c1*c1)*kB*300*ACC/m_)*rng.normal(size=v.shape); p+=.5*dt*v; F=force(p); v+=.5*dt*F/m_*ACC; s+=1
    if s%50==0:
        T.append((m_*v*v).sum()/ACC/(9*N*kB)); d=p[iu,0]-p[ju,0]; d-=L*np.round(d/L); h.append(np.linalg.norm(d,axis=1))
r=np.concatenate(h[len(h)//2:]); nf=len(h)-len(h)//2
gr=lambda lo,hi:((r>lo)&(r<hi)).sum()/nf/(N*(N-1)/2*(4/3*np.pi*(hi**3-lo**3))/L**3)
print('ps',s*dt/1000,'T',round(np.mean(T[len(T)//2:])),'g peak(2.7-2.9)',round(gr(2.7,2.9),2),'g min(3.3-3.7)',round(gr(3.3,3.7),2),'min O-O',round(r.min(),2)); json.dump({'box':L,'pos':p.round(3).tolist()},open('cover_frame.json','w'))
