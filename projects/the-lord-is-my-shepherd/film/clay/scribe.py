"""A small square-script hand after the Judean scrolls: letters written with a broad reed pen held at an angle, so horizontals are heavy and verticals light. y runs down; 0 = head line, 1 = base line."""
import numpy as np
from PIL import Image,ImageDraw
L={'א':[[(.02,.02),(.30,.38),(.80,1.0)],[(.78,.0),(.74,.26),(.50,.52)],[(.27,.36),(.08,.62),(.05,1.0)]],
'ד':[[(.0,-.10),(.02,.06),(.92,.05)],[(.68,.02),(.69,1.02)]],
'ה':[[(.02,-.08),(.04,.06),(.80,.05)],[(.72,.04),(.73,1.0)],[(.15,.50),(.12,1.0)]],
'ו':[[(.0,.02),(.20,.06),(.22,1.0)]],
'י':[[(.0,.0),(.20,.05),(.19,.42)]],
'כ':[[(.0,.02),(.56,.03),(.80,.20),(.83,.66),(.68,.95),(-.06,.97)]],
'ך':[[(.0,-.04),(.05,.06),(.58,.05)],[(.55,.04),(.57,1.50)]],
'ל':[[(.10,-.62),(.12,-.02),(.56,.06),(.60,.34),(.24,1.02)]],
'מ':[[(.0,-.02),(.17,.17),(.03,1.0)],[(.14,.22),(.42,.02),(.68,.14),(.76,.50),(.74,.97),(.32,.97)]],
'ם':[[(.0,.02),(.12,.07),(.12,.97)],[(.10,.06),(.74,.05),(.75,.97),(.08,.97)]],
'נ':[[(.10,.0),(.30,.05),(.34,.60),(.32,.96),(.0,.97)]]}
ADV={k:max(p[0] for s in v for p in s) for k,v in L.items()}
def curve(P,n=60):
    P=np.array(P,float)
    for _ in range(3):
        if len(P)<3: break
        Q=[P[0]]
        for a,b in zip(P[:-1],P[1:]): Q+= [a*.82+b*.18,a*.18+b*.82]
        Q[1:2]=[]; Q=Q+[P[-1]]; P=np.array(Q)
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; t=np.linspace(0,d[-1],n); return np.stack([np.interp(t,d,P[:,i]) for i in (0,1)],-1)
def write(text,h=120,nib=.215,ang=62,track=.26,space=.52,seed=5):
    """Visual image of the line, right to left. h = height of the letter body in pixels."""
    rs=np.random.RandomState(seed); W=sum((ADV[c]+track) if c!=' ' else space for c in text)+.6; im=Image.new('L',(int(W*h),int(2.75*h))); d=ImageDraw.Draw(im); x=W-.3; a=np.radians(ang); nv=np.array([np.cos(a),-np.sin(a)])*nib/2*h
    for c in text:
        if c==' ': x-=space; continue
        x-=ADV[c]; j=rs.normal(0,.012,2); sc=rs.normal(1,.02)
        for s in L[c]:
            P=(curve(s)*[1,sc]+[x+j[0],.85+j[1]])*h
            for p,q in zip(P[:-1],P[1:]): d.polygon([tuple(p-nv),tuple(p+nv),tuple(q+nv),tuple(q-nv)],fill=255); 
            for p in P: r=.030*h; d.ellipse([p[0]-r,p[1]-r,p[0]+r,p[1]+r],fill=255)
        x-=track
    return np.asarray(im,float)/255
if __name__=='__main__': Image.fromarray((255-write('מלך המלכים ואדני האדנים')*255).astype('uint8')).save('/tmp/scribe.png')
