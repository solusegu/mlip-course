"""Header pictures of the weeks, days, field guides and bonus units. One 640 x 320 drawing per page, named by its id in
the course (d4 = Day 4, w2 = Week 2, w5 = Bonus, ls, rc, b1, b2):

  build/pictures/<id>.svg    website, on the green of the page headers (build/pages.py)
  build/pictures/<id>.jpg    slides, on the navy of the dividers and day openers (deck/build_deck.js)
  build/pictures/alt.json    the description screen readers get, used by both

Run it only when a picture changes; the files it writes are committed. Needs numpy, scipy, ase, rdkit, contourpy and the
node modules of this repository. Seeds are fixed, so a rerun gives the same pictures. All are original drawings: d1 is the
Mueller-Brown surface with its relaxed path, d9, d11, d12, d13 and d15 follow small calculations made here, w1 and w3 use the water
snapshot in compute/cover_water.json, b2 the silicon gaps in compute/silicon_gap.json; the rest are diagrams.
"""
import json, os, subprocess, sys, tempfile
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = f'{ROOT}/build/pictures'
GREEN, NAVY = '#0A3733', '#12142B'

# ---------- drawing tools: sphere shading, 3D camera, contours, surfaces ----------
W,H=640,320; BG='#0A3733'; MINT='#63D6C6'; TEAL='#2FA093'; DEEP='#17665E'; PALE='#EAF6F3'; ORG='#F2913D'; LORG='#FFC27A'; VIO='#9AA5F0'; SLATE='#8FB0B8'; YEL='#EBCB62'; RED='#E8705A'
D=lambda f: json.load(open(f'{ROOT}/compute/{f}.json'))
rgb=lambda h:np.array([int(h[i:i+2],16) for i in (1,3,5)],float)
mix=lambda a,b,t:'#%02x%02x%02x'%tuple(int(round(v)) for v in np.clip((rgb(a) if isinstance(a,str) else a)*(1-t)+(rgb(b) if isinstance(b,str) else b)*t,0,255))
def ramp(cols,t):
    t=min(max(t,0),1)*(len(cols)-1); i=min(int(t),len(cols)-2); return mix(cols[i],cols[i+1],t-i)
class Pic:
    def __init__(s,k): s.k=k; s.e=[]; s.g={}
    def raw(s,x,z=0): s.e.append((z,len(s.e),x)); return s
    def _grad(s,col,fog):
        key=(col,round(min(max(fog,0),.9)*10)/10)
        if key not in s.g:
            c=rgb(col); f=key[1]; s.g[key]=(f'{s.k}g{len(s.g)}',mix(c*.35+165.75,BG,f),mix(c,BG,f),mix(c*.55,BG,f))
        return s.g[key][0]
    def ball(s,x,y,r,col,fog=0,z=0,op=1): return s.raw(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="url(#{s._grad(col,fog)})"'+(f' opacity="{op:.2f}"' if op<1 else '')+'/>',z)
    def dot(s,x,y,r,col,op=1,z=0,st=None,sw=1): return s.raw(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{col}"'+(f' opacity="{op:.2f}"' if op<1 else '')+(f' stroke="{st}" stroke-width="{sw}"' if st else '')+'/>',z)
    def ring(s,x,y,r,col=PALE,w=1.6,dash='2 6',op=.9,fill=None,fo=.09,z=0): return s.raw(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill or "none"}" fill-opacity="{fo}" stroke="{col}" stroke-opacity="{op}" stroke-width="{w}"'+(f' stroke-dasharray="{dash}"' if dash else '')+' stroke-linecap="round"/>',z)
    def glow(s,x,y,r,col,op=.5,z=0):
        i=f'{s.k}w{len(s.e)}'; return s.raw(f'<radialGradient id="{i}"><stop stop-color="{col}" stop-opacity="{op}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient><circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="url(#{i})"/>',z)
    def path(s,P,col=None,w=2,op=1,fill=None,close=False,dash=None,z=0,fo=1):
        P=np.asarray(P,float); d='M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in P)+('Z' if close else '')
        return s.raw(f'<path d="{d}" fill="{fill or "none"}"'+(f' fill-opacity="{fo:.2f}"' if fill and fo<1 else '')+(f' stroke="{col}" stroke-width="{w:.1f}" stroke-linejoin="round" stroke-linecap="round"' if col else '')+(f' stroke-opacity="{op:.2f}"' if op<1 else '')+(f' stroke-dasharray="{dash}"' if dash else '')+'/>',z)
    def arrow(s,a,b,col,w=2.2,h=8,op=1,z=0):
        a,b=np.array(a,float),np.array(b,float); u=(b-a)/max(np.linalg.norm(b-a),1e-6); n=np.array([-u[1],u[0]]); s.path([a,b-u*h*.7],col,w,op,z=z); return s.path([b,b-u*h+n*h*.55,b-u*h-n*h*.55],None,fill=col,close=True,fo=op,z=z)
    def rect(s,x,y,w,h,fill='none',st=None,sw=1.2,rx=8,op=1,fo=1,z=0,dash=None): return s.raw(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" fill-opacity="{fo}"'+(f' stroke="{st}" stroke-width="{sw}"' if st else '')+(f' opacity="{op}"' if op<1 else '')+(f' stroke-dasharray="{dash}"' if dash else '')+'/>',z)
    def text(s,x,y,t,col=PALE,size=13,anchor='middle',w=600,z=99,op=1): return s.raw(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-family="Plus Jakarta Sans,Helvetica,Arial,sans-serif" font-size="{size}" font-weight="{w}" fill="{col}"'+(f' opacity="{op}"' if op<1 else '')+f'>{t}</text>',z)
    def contour(s,X,Y,Z,levels,cols,line=None,lw=.8,z=0,fo=1):
        import contourpy
        g=contourpy.contour_generator(X,Y,Z,fill_type='OuterOffset',line_type='Separate'); L=[Z.min()-1]+list(levels)+[Z.max()+1]
        for i,(a,b) in enumerate(zip(L[:-1],L[1:])):
            if cols[i] is None: continue
            P,O=g.filled(a,b); d=''
            for p,o in zip(P,O):
                for u,v in zip(o[:-1],o[1:]): d+='M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in p[u:v-1])+'Z'
            if d: s.raw(f'<path d="{d}" fill="{cols[i]}" fill-rule="evenodd"'+(f' fill-opacity="{fo}"' if fo<1 else '')+'/>',z)
        if line:
            for l in levels:
                for p in g.lines(l): s.path(p,line,lw,.55,z=z)
    def save(s):
        defs=''.join(f'<radialGradient id="{i}" cx=".36" cy=".32" r=".72"><stop stop-color="{a}"/><stop offset=".45" stop-color="{b}"/><stop offset="1" stop-color="{c}"/></radialGradient>' for i,a,b,c in s.g.values())
        s.e.sort(key=lambda e:(e[0],e[1]))
        open(f'{DIR}/{s.k}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" fill="none"><rect width="{W}" height="{H}" fill="{BG}"/><defs>{defs}</defs>'+''.join(e[2] for e in s.e)+'</svg>')
class Cam:
    def __init__(s,yaw=0,pitch=0,scale=30,cx=W/2,cy=H/2,dist=40,at=(0,0,0),roll=0):
        a,b,c=np.radians([yaw,pitch,roll]); Y=np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]]); X=np.array([[1,0,0],[0,np.cos(b),-np.sin(b)],[0,np.sin(b),np.cos(b)]]); Z=np.array([[np.cos(c),-np.sin(c),0],[np.sin(c),np.cos(c),0],[0,0,1]])
        s.M=Z@X@Y; s.s,s.cx,s.cy,s.d,s.at=scale,cx,cy,dist,np.array(at,float)
    def __call__(s,p):
        q=(np.atleast_2d(p)-s.at)@s.M.T; k=s.s*s.d/(s.d-q[:,2]); return np.c_[s.cx+q[:,0]*k,s.cy-q[:,1]*k],k,q[:,2]
class S3:
    """atoms and rods in 3D, drawn back to front with depth fade"""
    def __init__(s): s.a=[]; s.b=[]
    def atom(s,p,r,col,fog=0,op=1): s.a.append((np.array(p,float),r,col,fog,op)); return s
    def rod(s,a,b,col=PALE,w=.14,fog=0,op=1,dash=None): s.b.append((np.array(a,float),np.array(b,float),col,w,fog,op,dash)); return s
    def draw(s,pic,cam,fade=.55,zr=None,z0=0):
        zs=[cam(a[0])[2][0] for a in s.a] or [0]; lo,hi=zr or (min(zs),max(zs)); f=lambda z:fade*np.clip((hi-z)/max(hi-lo,1e-6),0,1)
        for p,r,c,fg,op in s.a:
            xy,k,z=cam(p); x,y=xy[0]
            if -60<x<W+60 and -60<y<H+60: pic.ball(x,y,r*k[0],c,f(z[0])+fg,z0+z[0],op)
        for a,b,c,w,fg,op,ds in s.b:
            xy,k,z=cam(np.array([a,b])); pic.path(xy,mix(c,BG,min(.9,f(z.mean())+fg)),w*k.mean(),op,dash=ds,z=z0+min(z)-.02)
water=lambda: (lambda d:(np.array(d['pos']),d['box'],d['centre'],np.array(d['view'])))(D('cover_water'))
def around(p,L,c,n=1):
    """molecules re-centred on point c, with periodic copies"""
    q=p-c; q=q-L*np.round(q[:,:1]/L); sh=np.stack(np.meshgrid(*[range(-n,n+1)]*3),-1).reshape(-1,3)*L; return np.concatenate([q+k for k in sh])
def mol(smiles,seed=1):
    from rdkit import Chem, RDLogger; from rdkit.Chem import AllChem; RDLogger.DisableLog('rdApp.*')
    m=Chem.AddHs(Chem.MolFromSmiles(smiles)); AllChem.EmbedMolecule(m,randomSeed=seed); AllChem.MMFFOptimizeMolecule(m)
    X=m.GetConformer().GetPositions(); X-=X.mean(0); u=np.linalg.svd(X)[2]; u[2]*=np.sign(np.linalg.det(u)); return [a.GetSymbol() for a in m.GetAtoms()],X@u.T,[(b.GetBeginAtomIdx(),b.GetEndAtomIdx()) for b in m.GetBonds()]
ECOL={'H':PALE,'C':SLATE,'O':MINT,'N':VIO,'S':YEL,'F':'#B7E37A','P':VIO}; ERAD={'H':.3,'C':.46,'O':.46,'N':.46,'S':.6,'F':.42,'P':.6}
def put(S,m,T=np.eye(3),o=(0,0,0),col=None,fog=0,op=1,k=1,w=.16):
    s,X,B=m; X=X@np.asarray(T).T+np.array(o)
    for a,x in zip(s,X): S.atom(x,ERAD[a]*k,(col or ECOL).get(a,SLATE),fog,op)
    for i,j in B: S.rod(X[i],X[j],'#CFE0E4',w,fog,op)
    return X
def rot(a,b=0,c=0): return Cam(a,b,1,roll=c).M
MB=lambda x,y:sum(A*np.exp(a*(x-u)**2+b*(x-u)*(y-v)+c*(y-v)**2) for A,a,b,c,u,v in ((-200,-1,0,-10,1,0),(-100,-1,0,-10,0,.5),(-170,-6.5,11,-6.5,-.5,1.5),(15,.7,.6,.7,-1,1)))
def surface(pic,f,cam,x=(-1,1),y=(-1,1),n=46,cols=('#FFD9A0','#BFEFE4','#5FD4C4','#1F9184','#14635B','#0F4B45'),zs=1,z0=0,fo=1,vr=None):
    X,Y=np.meshgrid(np.linspace(*x,n),np.linspace(*y,n)); Z=f(X,Y); xy,k,d=cam(np.c_[X.ravel(),(Z*zs).ravel(),Y.ravel()]); xy=xy.reshape(n,n,2); d=d.reshape(n,n); lo,hi=vr or (Z.min(),Z.max()); gy,gx=np.gradient(Z*zs)
    for i in range(n-1):
        for j in range(n-1):
            c=ramp(cols,(Z[i:i+2,j:j+2].mean()-lo)/(hi-lo)); sh=np.clip(1+1.6*(gx[i,j]*.7+gy[i,j]*.5)*n/40,.74,1.2); c=mix(rgb(c)*sh,BG,0)
            pic.raw(f'<path d="M{xy[i,j,0]:.1f} {xy[i,j,1]:.1f}L{xy[i,j+1,0]:.1f} {xy[i,j+1,1]:.1f}L{xy[i+1,j+1,0]:.1f} {xy[i+1,j+1,1]:.1f}L{xy[i+1,j,0]:.1f} {xy[i+1,j,1]:.1f}Z" fill="{c}" stroke="{mix(c,BG,.18)}" stroke-width=".5"'+(f' opacity="{fo}"' if fo<1 else '')+'/>',z0+d[i:i+2,j:j+2].mean())
    return X,Y,Z
def gp(x,xt,yt,l=.5,s=1.,n=1e-3):
    K=lambda a,b:s*np.exp(-.5*((a[:,None]-b[None])/l)**2); Ki=np.linalg.inv(K(xt,xt)+n*np.eye(len(xt))); m=K(x,xt)@Ki@yt; C=K(x,x)-K(x,xt)@Ki@K(xt,x); return m,C

# ---------- the pictures ----------
def w1():
    P=Pic('w1'); p,L,c,V=water(); q=around(p,L,p[c,0])@V.T; r=np.linalg.norm(q[:,0],axis=1); S=S3(); cam=Cam(0,0,21,205,160,26)
    for w,d in zip(q,r):
        if d<4.95 and (w[0,2]<2.6 or d<.1):
            for h in w[1:]: S.atom(h,.33,PALE); S.rod(w[0],h,PALE,.13)
            S.atom(w[0],.7 if d<.1 else .56,ORG if d<.1 else MINT,-1 if d<.1 else 0)
            if d>.1: S.rod([0,0,0],w[0]*.9,LORG,.07)
    P.ring(205,160,122,fill='#5FD4C4',z=-50); S.draw(P,cam,.5)
    X=[372,440,508]; N=[6,5,4]; pts=[[(x,160+(i-(n-1)/2)*44) for i in range(n)] for x,n in zip(X,N)]; rng=np.random.default_rng(2)
    for i in range(6): P.path([(205+121*np.cos((i-2.5)*.2),160+121*np.sin((i-2.5)*.2)),pts[0][i]],MINT,1.3,.55,z=20)
    for a,b in zip(pts[:-1],pts[1:]):
        for u in a:
            for v in b: P.path([u,v],mix(MINT,LORG,rng.random()),1.1,.2+.5*rng.random()**2,z=21)
    for u in pts[2]: P.path([u,(585,160)],LORG,1.8,.75,z=21)
    for l,c_ in zip(pts,(MINT,MINT,LORG)):
        for x,y in l: P.ball(x,y,10,c_,z=22)
    P.glow(585,160,52,ORG,.6,22); P.ball(585,160,21,ORG,z=23); P.text(585,165,'E',BG,16); P.save()
F=lambda x:.5*(x*x-1)**2*1.3+.18*x
def d1():
    P=Pic('d1'); f=lambda x,y:np.tanh((np.minimum(MB(x,y),140)+60)/95); cam=Cam(60,48,118,330,165,9,at=(-.2,-.12,.8)); g=lambda X,Y:f(X,2*.8-Y)
    surface(P,g,cam,(-1.72,1.35),(-.5,2.1),44,zs=.62)
    R_=np.linspace([-.558,1.442],[.623,.028],41); s_=np.sin(np.linspace(0,np.pi,41)); R_[:,0]-=.25*s_; R_[:,1]-=.15*s_
    for _ in range(4000):
        e=1e-4; G=np.stack([(MB(R_[:,0]+e,R_[:,1])-MB(R_[:,0]-e,R_[:,1]))/(2*e),(MB(R_[:,0],R_[:,1]+e)-MB(R_[:,0],R_[:,1]-e))/(2*e)],1); t=np.zeros_like(R_); t[1:-1]=R_[2:]-R_[:-2]; t[1:-1]/=np.linalg.norm(t[1:-1],axis=1)[:,None]; F=-(G-(G*t).sum(1)[:,None]*t); F[[0,-1]]=0; R_+=np.clip(2e-5*F,-.004,.004); q=np.r_[0,np.cumsum(np.linalg.norm(np.diff(R_,axis=0),axis=1))]; R_=np.stack([np.interp(np.linspace(0,q[-1],41),q,R_[:,k]) for k in (0,1)],1)
    xy=cam(np.c_[R_[:,0],f(R_[:,0],R_[:,1])*.62+.06,1.6-R_[:,1]])[0]; P.path(xy,'#FFFFFF',2.6,z=50); P.ball(*xy[0],9,ORG,z=51); P.ball(*xy[-1],9,ORG,z=51); P.save()
def tile(P,x,y,kind,s=1.,hot=False,w=78,h=78,z=0):
    P.rect(x,y,w,h,BG,rx=10,z=z); P.rect(x,y,w,h,ORG if hot else MINT,ORG if hot else TEAL,1.8 if hot else 1,10,fo=.2 if hot else .09,z=z); cx,cy=x+w/2,y+h/2; S=S3(); rng=np.random.default_rng(int(x*7+y*3)); c=ORG if hot else MINT
    if kind=='xtal':
        for i in range(3):
            for j in range(3):
                for k in range(2): S.atom([i-1,j-1,k-.5],.3,c if (i+j+k)%2 else PALE)
        S.draw(P,Cam(24,18,17*s,cx,cy,12),.5,z0=z)
    elif kind=='mol': put(S,mol('CCO')); S.draw(P,Cam(20,10,13*s,cx,cy,20),.3,z0=z+5)
    elif kind=='ring': put(S,mol('c1ccccc1')); S.draw(P,Cam(15,52,10.5*s,cx,cy,20,roll=20),.4,z0=z+5)
    elif kind=='water':
        for i in range(5): o=rng.uniform(-.25,.25,3)+[[-1.5,1.4,0],[1.4,1.3,-.5],[0,-.1,.6],[-1.4,-1.5,.2],[1.5,-1.4,0]][i]; put(S,mol('O'),rot(*rng.uniform(0,360,3)),o)
        S.draw(P,Cam(0,0,12.5*s,cx,cy,20),.4,z0=z+5)
    elif kind=='slab':
        for i in range(4):
            for j in range(3): S.atom([i-1.5+.5*(j%2),-j*.86+.1,0],.48,SLATE if not hot else c)
        S.atom([0,1.05,.2],.34,ORG if not hot else PALE); S.draw(P,Cam(0,0,14.5*s,cx,cy+3,20),.2,z0=z+5)
    elif kind=='clus':
        g=(1+5**.5)/2
        for v in [(0,a,b*g) for a in(-1,1) for b in(-1,1)]+[(a,b*g,0) for a in(-1,1) for b in(-1,1)]+[(b*g,0,a) for a in(-1,1) for b in(-1,1)]: S.atom(v,.72,c)
        S.draw(P,Cam(20,20,12.5*s,cx,cy,14),.6,z0=z+5)
    elif kind=='amor':
        for i in range(24): S.atom(rng.uniform(-1.6,1.6,3),.42,[c,VIO,PALE][i%3])
        S.draw(P,Cam(0,0,15*s,cx,cy,14),.6,z0=z+5)
def d2():
    P=Pic('d2'); K=['xtal','mol','slab','water','amor','ring','clus','mol','water','slab','clus','xtal','ring','amor','water','xtal','mol','slab','clus','ring','xtal']
    for j in range(3):
        for i in range(7): tile(P,22+i*87,24+j*92,K[(j*7+i)%21],hot=(i,j) in ((3,1),(5,0)))
    P.save()
def d3():
    P=Pic('d3'); m=mol('OCC(=O)N',3); 
    for i,a in enumerate((0,125,248)):
        S=S3(); x=118+i*202; put(S,m,rot(0,0,a)); P.ring(x,112,76,MINT,1.4,'2 6',.7,MINT,.07); S.draw(P,Cam(0,0,23,x,112,30),.25); P.path([(x,194),(x,216)],LORG,2.4,.9)
        h=[14,33,52,25,44,18,37,10,28]
        for k,v in enumerate(h): P.rect(x-61+k*14,290-v,9.5,v,ramp((MINT,LORG,ORG),k/8),rx=2.5)
    P.save()
def graphpts(seed=4):
    rng=np.random.default_rng(seed); pts=[(330,160)]
    while len(pts)<46:
        q=rng.uniform([40,18],[620,302]); 
        if min(np.hypot(*(q-np.array(p))) for p in pts)>47: pts.append(tuple(q))
        elif rng.random()<.0008: break
    return np.array(pts)
def d4():
    P=Pic('d4'); p=graphpts(); D_=np.hypot(*(p[:,None]-p[None]).transpose(2,0,1)); A=(D_<88)&(D_>0); h=np.full(len(p),9); h[0]=0
    for k in range(1,6):
        for i in range(len(p)):
            if h[i]==9 and (A[i]&(h==k-1)).any(): h[i]=k
    cols=[ORG,LORG,MINT,TEAL,TEAL,TEAL]
    for i in range(len(p)):
        for j in range(i):
            if A[i,j]:
                k=max(h[i],h[j]); P.path([p[i],p[j]],LORG if k==1 else MINT if k==2 else TEAL,3 if k==1 else 1.9 if k==2 else 1.1,.95 if k==1 else .7 if k==2 else .4)
                if k<=2 and h[i]!=h[j]:
                    a,b=(i,j) if h[i]>h[j] else (j,i); 
                    for t in (.38,.62): q=p[a]*(1-t)+p[b]*t; P.dot(*q,4.2 if k==1 else 3.1,'#fff',.95 if t>.5 else .55,z=2)
    P.glow(*p[0],70,ORG,.5,1)
    for i,q in enumerate(p): k=min(h[i],5); P.ball(*q,[21,14,12,9.5,8,8][k],cols[k],[0,0,.05,.35,.5,.6][k],z=3)
    P.save()
def d5():
    P=Pic('d5'); L=[('Behler–Parrinello',62,160,0),('GAP',165,82,1),('SchNet',235,160,0),('DeePMD',235,238,2),('ACE',330,82,1),('NequIP',385,160,0),('MACE',500,82,3),('eSEN',480,160,0),('Allegro',500,238,2),('UMA',580,160,0)]; c=[MINT,VIO,TEAL,ORG]; L=[(n,150+(x-62)*.87,y,k) for n,x,y,k in L]; q={n:(x,y) for n,x,y,_ in L}
    def ln(a,b,col,w=6):
        (x1,y1),(x2,y2)=q[a],q[b]; m=(x1+x2)/2; P.raw(f'<path d="M{x1} {y1}C{m} {y1} {m} {y2} {x2} {y2}" stroke="{col}" stroke-width="{w}" stroke-linecap="round"/>')
    for a,b,k in (('Behler–Parrinello','GAP',VIO),('Behler–Parrinello','SchNet',MINT),('Behler–Parrinello','DeePMD',TEAL),('GAP','ACE',VIO),('SchNet','NequIP',MINT),('ACE','MACE',VIO),('NequIP','MACE',ORG),('NequIP','Allegro',TEAL),('NequIP','eSEN',MINT),('eSEN','UMA',MINT)): ln(a,b,k)
    for n,x,y,k in L: P.glow(x,y,34,c[k],.35,1); P.ball(x,y,14,c[k],z=2); P.text(x,y+36 if y>=121 else y-25,n,size=15)
    P.save()
def w2():
    P=Pic('w2'); rng=np.random.default_rng(1); P.path([(150,292),(490,28)],PALE,1.8,.7,dash='3 7'); 
    for k,s in ((34,.07),(17,.11)): P.path([(150,292-k*1.29),(490,28-k*1.29),(490,28+k*1.29),(150,292+k*1.29)],None,fill=MINT,close=True,fo=s)
    t=rng.normal(.5,.24,420); t=t[(t>.03)&(t<.97)][:330]; e=rng.normal(size=len(t))*9
    for a,b in zip(t,e): P.ball(150+340*a,292-264*a+b*1.1,5.4,MINT,min(.5,abs(b)/40),z=1)
    for a,b in ((.2,62),(.33,-58),(.62,70),(.74,-66),(.85,60)): x,y=150+340*a,292-264*a; P.path([(x,y),(x,y+b)],ORG,1.5,.7,dash='2 5',z=2); P.ball(x,y+b,7.5,ORG,z=3)
    P.save()
def d6():
    P=Pic('d6'); rng=np.random.default_rng(4); x=np.linspace(0,1,240); X=lambda t:70+t*520
    for k in range(5): P.path([(70,60+k*52),(590,60+k*52)],PALE,1,.1)
    tr=lambda a,b,c,n,s:a*np.exp(-x*b)+c+np.convolve(rng.normal(size=260)*n*np.exp(-np.linspace(0,1,260)*2.2),np.ones(3)/3,'same')[10:250]
    for a,b,c,col,w,n in ((.70,5.5,.30,VIO,2.4,.035),(.80,6.5,.17,MINT,3.2,.03),(.45,5,.07,ORG,3.6,.02)):
        y=tr(a,b,c,n,0); y=np.clip(y,0,1.04); p=np.c_[X(x),276-y*230]; P.path(np.r_[p,[[590,276],[70,276]]],None,fill=col,close=True,fo=.10); P.path(p,col,w); P.glow(*p[-1],26,col,.6); P.ball(*p[-1],7.5,col)
    P.path([(70,276),(590,276)],PALE,1.4,.5); P.save()
def d7():
    P=Pic('d7'); x=np.linspace(-1.5,1.5,160); X=lambda u:325+u*165; T=1.55*x**2; S_=.86*x**2; Y=lambda v:262-v*92
    k=Y(T)>22; P.path(np.c_[np.r_[X(x[k]),X(x[k])[::-1]],np.r_[Y(T[k]),Y(S_[k])[::-1]]],None,fill=ORG,close=True,fo=.16); P.path(np.c_[X(x),Y(S_)],ORG,4.2); P.path(np.c_[X(x[k]),Y(T[k])],MINT,4.2)
    for s in (-1,1):
        for u in (.78,1.12): P.arrow((X(s*u),Y(.86*u*u)-6),(X(s*u),Y(1.55*u*u)+9),PALE,2,8,.85)
    P.glow(325,250,46,ORG,.45); P.ball(325,249,15,PALE); P.save()
def d8():
    P=Pic('d8'); rng=np.random.default_rng(6); Q=[rng.normal(size=(26,2))*15+[-22,18]]; add=[rng.uniform(-1,1,(13,2))*[34,30]+[24,-22],rng.uniform(-1,1,(16,2))*[66,66]]
    for k,x in enumerate((118,320,522)):
        P.ring(x,160,86,PALE,1.4,None,.45,MINT,.04); al=np.concatenate(Q+add[:k]); al=al[np.hypot(*al.T)<78]; g=np.linspace(-90,90,60); X,Y=np.meshgrid(g,g); d=np.min([np.hypot(X-a,Y-b) for a,b in al],0); Z=np.where(np.hypot(X,Y)<85,-d,-99); P.contour(X+x,Y+160,Z,[-24,-13],[None,'#125750','#1B786D'])
        for a,b in np.concatenate(Q+add[:max(k-1,0)]) if k else Q[0]: 
            if np.hypot(a,b)<78: P.dot(x+a,160+b,3.6,MINT,z=1)
        if k:
            for a,b in add[k-1]:
                if np.hypot(a,b)<78: P.ball(x+a,160+b,6,ORG,z=2)
        if k<2: P.arrow((x+93,160),(x+110,160),PALE,2.4,9)
    P.save()
def d9():
    P=Pic('d9'); rng=np.random.default_rng(9); x=np.linspace(-2.6,3.,200); f=lambda u:.55*np.sin(2.1*u)+.18*u; xt=np.array([-1.7,-1.35,-1.,-.62,-.3,.05,.35,.7]); m,C=gp(x,xt,f(xt),.62,.55,2e-3); s=np.sqrt(np.clip(np.diag(C),0,None)); X=lambda u:60+(u+2.6)/5.6*530; Y=lambda v:165-v*88
    for k,o in ((2,.12),(1,.18)): P.path(np.c_[np.r_[X(x),X(x)[::-1]],np.clip(np.r_[Y(m+k*s),Y(m-k*s)[::-1]],8,312)],None,fill=ORG,close=True,fo=o)
    L=np.linalg.cholesky(C+1e-7*np.eye(200))
    for k in range(7): y=m+L@rng.normal(size=200)*.95; P.path(np.c_[X(x),np.clip(Y(y),6,314)],[MINT,LORG,VIO,PALE,MINT,LORG,VIO][k],2,.8)
    for a in xt: P.ball(X(a),Y(f(a)),8.5,'#FFFFFF',z=3)
    P.save()
def d10():
    P=Pic('d10'); q=[(205,160,1),(445,160,-1)]; rng=np.random.default_rng(3); k=[]
    while len(k)<62:
        u=rng.uniform([10,10],[630,310]); 
        if all(np.hypot(*(u-np.array(v)))>34 for v in k+[(205,160),(445,160)]): k.append(u)
        elif rng.random()<.002: break
    for u in k: P.ball(*u,8,TEAL,.62)
    for t in np.linspace(0,2*np.pi,18,endpoint=False)+.17:
        p=np.array([205+20*np.cos(t),160+20*np.sin(t)]); T=[p.copy()]
        for _ in range(420):
            e=sum(s*(p-np.array([a,b]))/np.hypot(*(p-np.array([a,b])))**3 for a,b,s in q); p=p+e/np.hypot(*e)*2.4; T.append(p.copy())
            if np.hypot(p[0]-445,p[1]-160)<20 or not(-30<p[0]<670 and -60<p[1]<380): break
        T=np.array(T); P.path(T,LORG,1.9,.8,z=1)
        if len(T)>50: m=len(T)//2; P.arrow(T[m-4],T[m+3],LORG,1.9,9,.95,z=1)
    for (a,b,s),c in zip(q,(ORG,VIO)): P.ring(a,b,82,PALE,1.8,'2 6',.95,c,.13,z=2); P.ball(a,b,20,c,z=3); P.path([(a-8,b),(a+8,b)],'#fff',3.4,z=4); s>0 and P.path([(a,b-8),(a,b+8)],'#fff',3.4,z=4)
    P.save()
def ls():
    P=Pic('ls'); X=[110,180,250,320]; N=[4,6,6,5]; L=[[(x,160+(i-(n-1)/2)*36) for i in range(n)] for x,n in zip(X,N)]; H_=[(ORG,72,8),(MINT,160,14),(VIO,248,22)]; rng=np.random.default_rng(3)
    for a,b in zip(L[:-1],L[1:]):
        for u in a:
            for v in b: P.path([u,v],PALE,1,.13+.25*rng.random()**2)
    for c,y,n in H_:
        for u in L[-1]: P.raw(f'<path d="M{u[0]} {u[1]}C{370} {u[1]} {380} {y} {425} {y}" stroke="{c}" stroke-width="1.8" stroke-opacity=".65"/>')
        P.glow(440,y,40,c,.5,1); P.ball(440,y,17,c,z=2); P.path([(462,y),(490,y)],c,2.2,.8); P.rect(492,y-34,104,68,c,c,1.4,10,fo=.13)
        g=[(502.5+16.6*(i%6),y-21+(i//6)*14) for i in range(24)]
        for i,(a,b) in enumerate(g): P.dot(a,b,4.4,c,1 if i<n else .16)
    for l in L:
        for u in l: P.ball(*u,9.5,SLATE,z=2)
    P.save()
def w3():
    P=Pic('w3'); p,L,c,V=water(); q=p-p[:,:1]*0; q=q-np.floor(q[:,:1]/L)*L-L/2; cam=Cam(32,20,10.6,330,160,60); S=S3(); sc=[cam(w[0])[2][0]-.5*np.hypot(*(cam(w[0])[0][0]-[345,150]))/10.6 for w in q]; hot=int(np.argmax(sc))
    for n,w in enumerate(q):
        for h in w[1:]: S.atom(h,.36,PALE,-1 if n==hot else 0); S.rod(w[0],h,PALE,.16)
        S.atom(w[0],.95 if n==hot else .68,ORG if n==hot else MINT,-1 if n==hot else 0)
    S.draw(P,cam,.6); h=L/2+.5; v=np.array([[x,y,z] for x in(-h,h) for y in(-h,h) for z in(-h,h)]); s,_,d=cam(v); far=np.argmin(d)
    for i in range(8):
        for j in range(i):
            if (np.abs(v[i]-v[j])>1).sum()==1: P.path([s[i],s[j]],'#CFF5ED',1.8,.35 if far in(i,j) else .9,z=-99 if far in(i,j) else 99)
    for dx,o in ((-222,.13),(222,.13)):
        for i in range(8):
            for j in range(i):
                if (np.abs(v[i]-v[j])>1).sum()==1: P.path([s[i]+[dx,dx*.0],s[j]+[dx,0]],'#CFF5ED',1.2,.25,dash='3 6',z=-120)
    P.save()
def d11():
    P=Pic('d11'); rng=np.random.default_rng(8); n=1500; T=np.zeros(n); x=.12
    for i in range(n): x+=(1-x)*.012+rng.normal()*.021; T[i]=x
    X=50+np.arange(n)/n*560; Y=248-T*118; e=int(n*.3); P.rect(50,40,X[e]-50,236,VIO,rx=8,fo=.10); P.rect(X[e],40,610-X[e],236,MINT,rx=8,fo=.07)
    m=T[e:].mean(); P.path([(X[e],248-m*118),(610,248-m*118)],'#fff',1.6,.75,dash='3 7',z=3); P.path(np.c_[X,Y][:e+1:2],VIO,2.4); P.path(np.c_[X,Y][e::2],MINT,2.4)
    for k in range(4):
        cx=X[e]+(610-X[e])*(k+.5)/4; P.rect(cx-(610-X[e])/8+4,254,(610-X[e])/4-8,12,ORG,rx=6,fo=.85); b=T[e+(n-e)*k//4:e+(n-e)*(k+1)//4].mean(); P.ball(cx,248-b*118,9,ORG,z=4)
    P.save()
def d12():
    P=Pic('d12'); rng=np.random.default_rng(2); n=260; W_=np.cumsum(rng.normal(size=(30,n,2)),1)*5.2
    for w in W_:
        for k in range(5): i=k*n//5; j=(k+1)*n//5+1; P.path(w[i:j:3]+[330,160],ramp((ORG,LORG,MINT,TEAL,DEEP),k/4),1.9,.85-.09*k,z=-k)
    for k,t in enumerate((65,146,n)): r=np.sqrt(2*t); P.raw(f'<ellipse cx="330" cy="160" rx="{r*5.2:.0f}" ry="{r*5.2:.0f}" stroke="{PALE}" stroke-width="1.8" stroke-dasharray="2 7" stroke-linecap="round" stroke-opacity="{.95-.15*k}"/>',5)
    P.glow(330,160,44,ORG,.8,6); P.ball(330,160,11,ORG,z=7); P.save()
DW=lambda x:(x*x-1)**2*1.0+.16*x
def d13():
    P=Pic('d13'); x=np.linspace(-1.75,1.75,350); rng=np.random.default_rng(7); f=DW(x); V=np.zeros_like(x); X=lambda u:330+u*158; Y=lambda v:262-v*150; g=lambda q,h=1e-3:(np.interp(q+h,x,f+V)-np.interp(q-h,x,f+V))/(2*h); q=-1.; snap=[f.copy()]
    for k in range(360):
        for _ in range(40): q=np.clip(q-g(q)*.004+rng.normal()*np.sqrt(2*.05*.004),-1.7,1.7)
        V+=.012*np.exp(-(x-q)**2/(2*.13**2))
        if k%30==29: snap.append(f+V)
    for i,(a,b) in enumerate(zip(snap[:-1],snap[1:])): 
        P.path(np.c_[np.r_[X(x),X(x)[::-1]],np.clip(np.r_[Y(a),Y(b)[::-1]],24,330)],BG,.7,1,ramp((ORG,LORG,'#D9E6B8',MINT,TEAL),i/11),True,fo=.85)
    k=Y(f)>24; P.path(np.r_[np.c_[X(x[k]),Y(f[k])],[[X(x[k][-1]),320],[X(x[k][0]),320]]],None,fill='#0F4B45',close=True,z=1); P.path(np.c_[X(x[k]),Y(f[k])],'#fff',4,z=2); P.ball(X(-1.02),Y(DW(-1.02))-14,13,ORG,z=3); P.save()
def d14():
    P=Pic('d14'); a=42; g=.30; X0,Y0=195,276; n,m=7,6
    f=lambda i,j,s:(X0+i*a+s*g*j*a*1.15,Y0-j*a)
    for i in range(n):
        for j in range(m):
            for u,v in ((1,0),(0,1)):
                if i+u<n and j+v<m: P.path([f(i,j,0),f(i+u,j+v,0)],PALE,1.2,.22,dash='2 5'); P.path([f(i,j,1),f(i+u,j+v,1)],MINT,2.6,.65,z=1)
            P.ring(*f(i,j,0),8,PALE,1.2,None,.28); P.ball(*f(i,j,1),11.5,ramp((TEAL,MINT,LORG,ORG),j/(m-1)),z=2)
    x,y=f(n-1,m-1,1); P.arrow((x+22,y),(x+82,y),ORG,5,17,z=3); x,y=f(0,0,1); P.arrow((x-22,y),(x-82,y),MINT,5,17,z=3); P.save()
def d15():
    P=Pic('d15'); rng=np.random.default_rng(3); res=[]
    def rel(x):
        for it in range(3500):
            d=x[:,None]-x[None]; r2=(d**2).sum(-1)+np.eye(13); i6=1/r2**3; f=((12*i6*i6-6*i6)/r2*(1-np.eye(13)))[...,None]*d; x=x+np.clip(4*f.sum(1)*(.004 if it<600 else .0009),-.06,.06)
        d=x[:,None]-x[None]; r2=(d**2).sum(-1)+np.eye(13); return 4*((1/r2**6-1/r2**3)*(1-np.eye(13))).sum()/2,x-x.mean(0)
    for _ in range(40): res.append(rel(rng.normal(size=(13,3))*.95))
    p=(1+5**.5)/2; I=np.array([(0,0,0)]+[(0,a,b*p) for a in(-1,1) for b in(-1,1)]+[(a,b*p,0) for a in(-1,1) for b in(-1,1)]+[(b*p,0,a) for a in(-1,1) for b in(-1,1)])/1.9*1.08; best=rel(I)
    res=sorted([r for r in res if r[0]>best[0]+.5],key=lambda r:r[0]); E=[r[0] for r in res]; x=np.linspace(60,600,300); f=lambda x:78+176*np.exp(-((x-330)/118)**2)-13*np.sin((x-330)/17)*np.clip(np.abs(x-330)/90,0,1); P.path(np.r_[np.c_[x,f(x)+30],[[600,330],[60,330]]],None,fill=TEAL,close=True,fo=.2); P.path(np.c_[x,f(x)+30],MINT,3.5)
    pick=[res[i] for i in np.linspace(0,len(res)-1,6).astype(int)]; slots=[(232,3),(432,2),(190,1),(478,0),(118,4),(550,5)]
    order=[0,1,2,3,4,5]
    for k,(xx,_) in zip(order,slots): S=S3(); [S.atom(a,.5,ramp((MINT,TEAL),k/5)) for a in pick[k][1]]; S.draw(P,Cam(20,15,14.5,xx,f(xx)-7,14),.5,z0=5)
    S=S3(); [S.atom(a,.5,ORG) for a in best[1]]; P.glow(330,205,84,ORG,.55,8); S.draw(P,Cam(18,12,22,330,212,14),.4,z0=20); P.save()
def lens(P,x,y,r,col,draw,z):
    P.dot(x,y,r,'#0D4540',z=z); P.raw(f'<clipPath id="{P.k}c{z}"><circle cx="{x}" cy="{y}" r="{r}"/></clipPath><g clip-path="url(#{P.k}c{z})">',z+.01); Q=Pic(P.k); Q.g=P.g; draw(Q); Q.e.sort(key=lambda e:(e[0],e[1])); P.raw(''.join(e[2] for e in Q.e).replace(P.k+'w',f'{P.k}w{z}_')+'</g>',z+.02); P.ring(x,y,r,col,2.4,None,1,z=z+.03)
def solv(S,ec,v,d=1.97,fog=0):
    s,X,B=ec; o=[i for i,a in enumerate(s) if a=='O' and sum(i in b for b in B)==1][0]; c=[j for b in B if o in b for j in b if j!=o][0]; u=X[c]-X[o]; u/=np.linalg.norm(u); v=v/np.linalg.norm(v); w=np.cross(u,v); C=u@v; K=np.array([[0,-w[2],w[1]],[w[2],0,-w[0]],[-w[1],w[0],0]]); Q=np.eye(3)+K+K@K/(1+C); Y=(X-X[o])@Q.T+v*d
    for a,x in zip(s,Y): S.atom(x,ERAD[a]*1.05,ECOL[a],fog)
    for i,j in B: S.rod(Y[i],Y[j],'#CFE0E4',.18,fog)
    S.rod([0,0,0],Y[o]*.8,LORG,.12,0,1,'2 5')
def oxide(S,x0,x1,y0,n,depth=2,li=ORG,a=2.85,dy=4.7,skip=(),fog=0):
    for l in range(n):
        for i in np.arange(x0,x1,a):
            for k in range(-depth,depth+1):
                o=(k%2)*a/2; y=y0+l*dy; z=k*a*.866
                S.atom([i+o,y,z],.62,VIO,fog); S.atom([i+o+a/2,y+1.0,z+.8],.78,MINT,fog); S.atom([i+o,y-1.0,z-.8],.78,MINT,fog)
                if l<n-1 and (l,int(round((i-x0)/a)),k) not in skip: S.atom([i+o,y+dy/2,z],.62,li,fog)
def w4():
    P=Pic('w4'); X=[112,254,396,538]; 
    def A(Q): S=S3(); oxide(S,-7,7,-7.05,4,1); S.draw(Q,Cam(12,12,9.6,X[0],160,60),.45)
    def B(Q):
        S=S3(); ec=mol('O=C1OCCO1'); i=1; S.atom([0,0,0],.8,ORG,-1)
        for v in ((1,1,.7),(-1,1,-.7),(-1,-1,.7),(1,-1,-.7)): solv(S,ec,np.array(v,float))
        S.draw(Q,Cam(0,0,11.5,X[1],160,40),.4)
    def C(Q):
        S=S3(); [S.atom([x,-j*2.2,z],1.33,SLATE,.1*j) for j in range(3) for x,z in [(i*2.77+(k%2)*1.38+(j%3)*1.38,k*2.4) for i in range(-3,4) for k in range(-1,2)]]
        for x in (-2.77,2.77): S.atom([x,1.9,0],.7,'#56707A',-1); S.atom([x,3.05,0],.68,ORG,-1)
        S.atom([-.1,5.4,0],.68,MINT); S.atom([1.1,5.4,0],.68,MINT); S.draw(Q,Cam(-14,16,10.5,X[2],172,60),.4)
    def D_(Q): S=S3(); put(S,mol('CC(=O)Nc1ccc(O)cc1')); S.draw(Q,Cam(0,0,13,X[3],160,40,roll=52),.3)
    for k,(x,f,c) in enumerate(zip(X,(A,B,C,D_),(ORG,MINT,SLATE,VIO))): lens(P,x,160,66,c,f,k+1)
    P.save()
def graph(S,x0,x1,ys,depth,col=SLATE,fog=0):
    for y in ys:
        P=[]
        for i in range(-1,int((x1-x0)/2.46)+2):
            for k in range(-depth,depth+1):
                for b in (0,1): P.append((x0+i*2.46+(k%2)*1.23,y,k*2.13+b*1.42))
        P=[p for p in P if x0-.1<=p[0]<=x1+.1]
        for i,p in enumerate(P):
            S.atom(p,.42,col,fog)
            for q in P[:i]:
                if np.hypot(p[0]-q[0],p[2]-q[2])<1.6: S.rod(p,q,col,.2,fog)
def d16():
    P=Pic('d16'); S=S3(); cam=Cam(-6,13,14.2,325,165,70); graph(S,-21,-9,[-8,-4.65,-1.3,2.05,5.4,8.75],1); rng=np.random.default_rng(4)
    for y in (-6.3,-2.97,.38,3.7,7.1):
        for x in np.arange(-19.4,-9,3.7): 
            if rng.random()<.82: S.atom([x+rng.normal()*.2,y,0],.66,ORG,-.4)
    oxide(S,9.6,22,-9.4,5,1); ec=mol('O=C1OCCO1'); n=0; pts=[]
    while len(pts)<9 and n<4000:
        n+=1; q=rng.uniform([-5,-8.6,-2.4],[5.6,8.6,2.4]); 
        if all(np.linalg.norm((q-u)*[1,1,.6])>4.6 for u in pts): pts.append(q)
    for i,q in enumerate(pts): put(S,ec,rot(*rng.uniform(0,360,3)),q,k=1.15,fog=.12)
    for x,y in ((-6.6,-3),(-2.6,.5),(1.6,-.8),(6.4,1.9)): S.atom([x,y,3.2],.85,ORG,-1)
    S.draw(P,cam,.45); c=cam(np.array([[-7.8,-3.1,3.4],[-3.4,.2,3.4],[-1.7,.4,3.4],[.8,-.6,3.4],[2.5,-.5,3.4],[5.5,1.6,3.4]]))[0]
    for i in (0,2,4): P.arrow(c[i],c[i+1],LORG,2.6,10,z=80)
    P.save()
def d17():
    P=Pic('d17'); S=S3(); ec=mol('O=C1OCCO1'); cam=Cam(12,8,31,330,160,34); rng=np.random.default_rng(3); T=[]
    for v in ((1,.75,.55),(-1,.8,-.5),(-.95,-.8,.6),(1,-.75,-.6)): solv(S,ec,np.array(v,float))
    n=0
    while len(T)<13 and n<5000:
        n+=1; q=rng.uniform([-10.5,-5.2,-6],[10.5,5.2,-1]); 
        if np.hypot(q[0],q[1]*1.1)>6 and all(np.linalg.norm(q-u)>3.6 for u in T): T.append(q)
    for q in T: put(S,ec,rot(*rng.uniform(0,360,3)),q,fog=.5)
    S.atom([0,0,0],.8,ORG,-1); S.draw(P,cam,.35); P.glow(330,160,80,ORG,.55,-8); P.ring(330,160,31*2.75,PALE,1.7,'2 6',.8,z=-7); P.save()
def slab(S,n=6,m=3,layers=3,a=2.77,col=SLATE,fn=None):
    t=[]
    for l in range(layers):
        for i in range(-n,n+1):
            for k in range(-m,m+1):
                p=np.array([i*a+(k%2)*a/2+l*a/2,-l*2.26,k*a*.866+l*.8]); S.atom(p,1.34,col if l==0 else TEAL,0 if l==0 else .3); l==0 and t.append(p)
    return t
def d18():
    P=Pic('d18'); S=S3(); t=slab(S,5,3,3); cam=Cam(-16,27,17.2,320,212,60); near=lambda x,z:min(t,key=lambda p:np.hypot(p[0]-x,p[2]-z)); O_=lambda p:S.atom(p,.78,MINT,-1); Hh=lambda p:S.atom(p,.48,PALE,-1)
    a=np.array([-11.5,8.6,1]); O_(a); O_(a+[1.2,.35,0]); S.rod(a,a+[1.2,.35,0],PALE,.3)
    p=near(-7,2)+[0,2.0,0]; O_(p); O_(p+[1.05,.95,0]); Hh(p+[1.95,.65,.2]); S.rod(p,p+[1.05,.95,0],PALE,.3)
    p=near(-1.4,1)+[1.38,1.5,.8]; O_(p); 
    p=near(4,2)+[0,2.0,0]; O_(p); Hh(p+[.7,.68,0]); S.rod(p,p+[.7,.68,0],PALE,.26)
    p=np.array([10.4,7.4,1]); O_(p); Hh(p+[.78,.55,0]); Hh(p+[-.78,.55,0]); S.rod(p,p+[.78,.55,0],PALE,.26); S.rod(p,p+[-.78,.55,0],PALE,.26)
    S.draw(P,cam,.45); pt=lambda x,y,z=1:cam([x,y,z])[0][0]
    for A,B,C in (((-10.6,7.2),(-9.6,5.4),(-7.6,4.5)),((-4.5,3.2),(-2.9,4.4),(-1,3.1)),((1.1,3.0),(2.4,4.2),(3.6,3.3)),((6.2,3.3),(8.2,4),(9.6,5.8))):
        u=np.linspace(0,1,16)[:,None]; c=(1-u)**2*pt(*A)+2*u*(1-u)*pt(*B)+u**2*pt(*C); P.path(c[:-1],ORG,3,z=80); P.arrow(c[-4],c[-1],ORG,3,11,z=81)
    P.save()
def rc():
    P=Pic('rc'); a=34; rng=np.random.default_rng(4); p=[((i+.5*(j%2))*a+6,j*a*.866+8,i,j) for i in range(-1,20) for j in range(-1,12)]
    for x,y,i,j in p: P.ball(x,y,a/2+.4,SLATE,.42)
    ax=lambda i,j:(i-(j-(j&1))//2,j)
    for x,y,i,j in p:
        q,r_=ax(i,j); s=(q-r_)%3; hx,hy=x+a/2,y+a*.289; t=hx/W; on=(s==0 and rng.random()<np.clip((t-.12)*2.3,0,1)) 
        if on: P.ball(hx,hy,9.5,ORG,0,2)
    P.save()
def d19():
    P=Pic('d19'); m=mol('CC(=O)Nc1ccc(O)cc1'); S=S3(); s,X,B=m; rng=np.random.default_rng(7); cam=Cam(0,0,27,330,160,34,roll=-8); k=[]; n=0
    while n<60000 and len(k)<240:
        n+=1; q=rng.uniform([-12,-6.5,-6],[12,6.5,1.6]); d=np.linalg.norm(X-q,axis=1).min()
        if d>3.05 and (q[2]<-2.2 or d<5.4 or True) and not(q[2]>-1.5 and d<3.6) and all(np.linalg.norm(q-u)>1.75 for u in k): k.append(q)
    for q in k: d=np.linalg.norm(X-q,axis=1).min(); S.atom(q,.98,ramp((MINT,TEAL,DEEP),(d-3)/3.5),.30)
    put(S,m,col={'C':LORG,'O':ORG,'N':VIO,'H':PALE},k=1.12,w=.2,fog=-1); O=[i for i,a in enumerate(s) if a=='O']+[i for i,a in enumerate(s) if a=='N']; S.draw(P,cam,.42,zr=(-6,1.6))
    for i in O: j=min((q for q in k if q[2]>-3),key=lambda q:np.linalg.norm(q-X[i])); P.path(cam(np.array([X[i],j]))[0],'#fff',2.4,.95,dash='1 6',z=50); P.ball(*cam(j)[0][0],25,MINT,.05,z=1.7)
    P.save()
def d20():
    P=Pic('d20'); from ase.build import nanotube,molecule; S=S3(); t=nanotube(6,6,length=5); X=t.positions-t.positions.mean(0); X=X[:,[2,1,0]]; M=rot(0,0,14)
    def net(X,c,off,sc=1,fog=0,r=.42):
        X=X*sc+np.array(off); d=np.linalg.norm(X[:,None]-X[None],axis=-1)
        for i in range(len(X)):
            S.atom(X[i],r*sc,c,fog)
            for j in range(i):
                if d[i,j]<1.62*sc: S.rod(X[i],X[j],c,.17*sc,fog)
    net(X@M.T,MINT,(-6.6,1.3,0)); c=molecule('C60').positions; net(c-c.mean(0),ORG,(3.4,3.4,0),1.0); rng=np.random.default_rng(2)
    for i in range(4):
        for j in range(4):
            for k in range(4):
                if max(i,j,k)==3 or min(i,j,k)==0: S.atom(np.array([12.3,-2.7,0])+(np.array([i,j,k])-1.5)@rot(30,22).T*1.9,.95,[VIO,YEL,SLATE,MINT,ORG][rng.integers(5)])
    for i in range(9): x=np.array([-1.2+i*1.05,-5.0+.42*(-1)**i+.5*np.sin(i*.8),1]); S.atom(x,.5,LORG if i%2 else VIO); i and S.rod(x,y_,PALE,.2); y_=x
    S.draw(P,Cam(0,0,18.5,300,165,60),.5); P.save()
def w5():
    P=Pic('w5'); s,X,B=mol('OCC=O',4); X=X-X.mean(0); g=(np.linspace(0,W,190),np.linspace(0,H,96)); GX,GY=np.meshgrid(*g); sc=52; Z=0*GX; A={'H':(.5,.55),'C':(1.,.62),'O':(1.5,.62)}
    for a,x in zip(s,X): h,w=A[a]; Z+=h*np.exp(-(((GX-330)/sc-x[0])**2+((GY-160)/-sc-x[1])**2+.3*x[2]**2)/(2*w*w))
    L=[.05,.12,.24,.42,.66,.95,1.3]; P.contour(GX,GY,Z,L,[None]+[ramp(('#0F4B45','#14635B','#1F9184','#5FD4C4','#FFD9A0',ORG),i/6) for i in range(7)],line='#CFF5ED',lw=1)
    S=S3(); put(S,(s,X,B),col={'C':'#D5E2E6','O':'#FFFFFF','H':PALE},k=.55,w=.1); S.draw(P,Cam(0,0,sc,330,160,60),.1,z0=20); P.save()
def b1():
    P=Pic('b1'); S=S3(); cam=Cam(0,0,17,0,160,60); rng=np.random.default_rng(5); 
    for i in range(8):
        for j in range(-5,6): P.ball(22+i*24,160+j*28+(i%2)*14,14.2,SLATE,.12+.03*(7-i))
    for j in range(12): x,y=190+rng.uniform(-9,9)-(j%4==3)*24,20+j*25.5; P.glow(x,y,15,LORG,.55,2); P.dot(x,y,4.6,LORG,z=3); P.path([(x-2.4,y),(x+2.4,y)],BG,1.4,z=4)
    for j in range(5): 
        y=38+j*61; P.ring(258,y,23,PALE,1.2,'2 5',.5,MINT,.12,z=2); P.ball(258,y,12,ORG,z=3); P.path([(253,y),(263,y)],'#fff',2.4,z=4); P.path([(258,y-5),(258,y+5)],'#fff',2.4,z=4)
    k=[]
    while len(k)<17:
        q=rng.uniform([305,20],[625,300]); 
        if all(np.hypot(*(q-u))>46 for u in k): k.append(q)
        elif rng.random()<.0005: break
    for i,q in enumerate(k): 
        pos=i%2==0; P.ball(*q,11,ORG if pos else VIO,.28+.25*(q[0]-300)/330,z=1); P.path([(q[0]-4.5,q[1]),(q[0]+4.5,q[1])],'#fff',2,.75,z=2); pos and P.path([(q[0],q[1]-4.5),(q[0],q[1]+4.5)],'#fff',2,.75,z=2)
    x=np.linspace(0,640,300); y=np.where(x<208,262,np.where(x<258,262-(x-208)/50*128,134-74*(1-np.exp(-(x-258)/62)))); P.path(np.c_[x,y],BG,9,.75,z=8); P.path(np.c_[x,y],'#fff',3.6,z=9); P.save()
def b2():
    P=Pic('b2'); d=D('silicon_gap'); x=np.array(d['dos']['x']); g=np.array(d['dos']['true']); eg=1.171; X=lambda e:120+(e-x[0])/(x[-1]-x[0])*420; cols=[MINT,LORG,'#F5A860',ORG]; vb=x<.55
    for k,(T,gap) in enumerate([(0,eg)]+[(t['T'],t['gap']) for t in d['T']]):
        s=(eg-gap)/2; w=np.array([np.interp(e-s,x,np.where(x<eg/2,g,0)) + np.interp(e+s,x,np.where(x>=eg/2,g,0)) for e in x]); sm=.5+k*.9; ker=np.exp(-.5*(np.arange(-12,13)/ (sm+.6))**2); w=np.convolve(np.pad(w,12,'edge'),ker/ker.sum(),'valid'); y=104+k*62; h=w/3.0*76; P.path(np.r_[np.c_[X(x),y-h],[[X(x[-1]),y],[X(x[0]),y]]],None,fill=mix(cols[k],BG,.62),close=True,z=k*2); P.path(np.c_[X(x),y-h],cols[k],3,z=k*2+1); m=X(eg/2); l=(X(gap)-X(0))/2; P.arrow((m,y-17),(m-l,y-17),'#fff',2,8,z=20); P.arrow((m,y-17),(m+l,y-17),'#fff',2,8,z=20)
    P.save()

ALT = {
    "w1": "An atom and its neighbours feed a small neural network that returns an energy",
    "d1": "A curved energy surface with a white path running between two valleys",
    "d2": "A grid of small structures of different kinds, two of them highlighted",
    "d3": "One molecule in three orientations, each with an identical set of bars below it",
    "d4": "A graph of atoms with messages moving along the edges to a central atom",
    "d5": "A branching line from Behler–Parrinello networks to MACE, Allegro and UMA",
    "w2": "Predicted against reference values along a diagonal, with a few orange outliers",
    "d6": "Three error curves falling and then levelling off",
    "d7": "A wide orange energy curve and a steeper green one, with arrows between them",
    "d8": "Three circles in which the covered area grows as orange points are added",
    "d9": "Seven model curves that agree at the data points and fan out beyond them",
    "d10": "Field lines between two charges running outside their dotted cutoff circles",
    "ls": "A grey network feeding three coloured output heads with different data sizes",
    "w3": "A cube of water molecules with faint copies of the box on both sides",
    "d11": "A fluctuating signal that settles, then is averaged over four blocks",
    "d12": "Thirty random walks spreading from one point, with three dashed circles",
    "d13": "A double well filled by coloured layers until the barrier can be crossed",
    "d14": "A square lattice of atoms sheared sideways by two arrows",
    "d15": "Clusters along an energy curve with the best one, in orange, at the bottom",
    "w4": "Four round views: a layered oxide, a solvated ion, a metal surface and a drug molecule",
    "d16": "Graphite, a liquid electrolyte and a layered cathode with lithium moving across",
    "d17": "A lithium ion surrounded by four ethylene carbonate molecules",
    "d18": "The steps of oxygen reduction shown on a metal surface",
    "rc": "A metal surface with more and more adsorbed atoms towards the right",
    "d19": "A drug molecule surrounded by the atoms of a pocket, with three dotted contacts",
    "d20": "A carbon nanotube, a fullerene, a chain molecule and a mixed alloy particle",
    "w5": "Coloured contours of electron density around a small molecule",
    "b1": "A charged electrode, a layer of ions, and the potential rising into the liquid",
    "b2": "Four density-of-states curves with a gap that narrows with temperature"
}

SHOT = '''const {chromium}=require(process.argv[2]+'/node_modules/playwright');(async()=>{const [dir,out,...ids]=process.argv.slice(3);const b=await chromium.launch();
const p=await b.newPage({viewport:{width:640,height:320},deviceScaleFactor:2});for(const k of ids){await p.goto('file://'+dir+'/'+k+'.html');await p.screenshot({path:out+'/'+k+'.jpg',type:'jpeg',quality:90})}
await b.close()})()'''
FADE = '-webkit-mask-image:linear-gradient(90deg,transparent 0,#000 16%)'      # the left edge runs into the title area
WEEKFADE = FADE + ',linear-gradient(0deg,transparent 0,#000 14%);-webkit-mask-composite:source-in'    # and the lower edge, above the list of days

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for BG, DIR in ((GREEN, OUT), (NAVY, tmp)):
            for k in ALT: globals()[k]()
        for k in ALT:
            open(f'{tmp}/{k}.html', 'w').write(f'<!doctype html><body style="margin:0;background:{NAVY}"><div style="width:640px;height:320px;{WEEKFADE if k[0] == "w" else FADE}">' + open(f'{tmp}/{k}.svg').read() + '</div></body>')
        open(f'{tmp}/shot.js', 'w').write(SHOT)
        subprocess.run(['node', f'{tmp}/shot.js', ROOT, tmp, OUT, *ALT], check=True)
    json.dump(ALT, open(f'{OUT}/alt.json', 'w'), ensure_ascii=False, indent=1)
    size = lambda e: sum(os.path.getsize(f'{OUT}/{k}.{e}') for k in ALT) / 1e6
    print(f'{len(ALT)} pictures: svg {size("svg"):.1f} MB, jpg {size("jpg"):.1f} MB')
