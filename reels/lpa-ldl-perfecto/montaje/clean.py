import cv2,numpy as np,sys
from concurrent.futures import ThreadPoolExecutor
cv2.setNumThreads(1)
F=lambda i:cv2.imread(f'f/{i+1:05d}.jpg');M=lambda i:cv2.imread(f'm/{i:05d}.png',0)
def plate(fr):
    S=[];
    for i in fr:
        im=F(i).astype(np.float32);p=cv2.dilate(M(i),np.ones((25,25)))>20;im[p]=np.nan;S.append(im)
    P=np.nanmedian(np.stack(S),0);h=np.isnan(P[...,0]).astype(np.uint8)
    return cv2.inpaint(np.nan_to_num(P).astype(np.uint8),h,5,cv2.INPAINT_TELEA).astype(np.float32),h
Z1=plate([*range(496,526,6),*range(1090,1200,8)])
SH=[(0,213,Z1),(335,527,Z1),(527,742,plate([*range(529,548,4),*range(700,741,5)])),(742,923,Z1),(923,1085,plate([*range(925,933,2),*range(1068,1084,3)])),(1209,1305,plate([*range(1209,1214,2),*range(1294,1305,2)]))]
def ov(i):
    o=np.zeros((1280,720),np.float32)
    if i<92:o[250:392]=1
    if 82<=i<213:o[425:735]=1
    if 742<=i<923:o[315:600]=1
    o[140:405,480:]=1
    return o
def ov2(i):
    o=np.zeros((1280,720),np.float32);o[140:405,480:]=1
    if i<92:o[250:392]=1
    return o
def job(a):
    i,P=a;im=F(i).astype(np.float32);o=ov(i)
    words=82<=i<213 or 742<=i<923
    if i<213:P=cv2.warpAffine(P,WS[i],(720,1280),flags=cv2.INTER_LINEAR+cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    m=M(i).astype(np.float32)/255
    val=((o<.5)&(m<.05)).astype(np.float32);val[760:]=0
    b=lambda x:cv2.resize(cv2.GaussianBlur(cv2.resize(x,(90,160),interpolation=cv2.INTER_AREA),(0,0),6),(720,1280))
    k=np.dstack([(b(im[...,c]*val)+1e-3)/(b(P[...,c]*val)+1e-3) for c in range(3)])
    Q=np.clip(P*np.clip(k,.85,1.18),0,255)
    if words:
        B,G,R=cv2.split(im);pur=((B>G+14)&(R>G+4)&(o>.5)).astype(np.uint8)
        pur=cv2.morphologyEx(pur,cv2.MORPH_OPEN,np.ones((3,3)))
        near=cv2.dilate(pur,np.ones((23,23)))>0
        wh=near&(im.min(2)>150)&(im.max(2)-im.min(2)<45)
        T=cv2.dilate((pur>0)|wh,np.ones((5,5),np.uint8)) if 0 else cv2.dilate(((pur>0)|wh).astype(np.uint8),np.ones((5,5)))
        T=cv2.GaussianBlur(T.astype(np.float32),(0,0),1)[...,None]
        q=im*(1-T)+Q*T
        s=cv2.GaussianBlur(cv2.erode(ov2(i),np.ones((9,9))),(0,0),4)[...,None];q=q*(1-s)+Q*s
        np.save(f'c/{i:05d}.npy',Q.astype(np.uint8))
        cv2.imwrite(f'c/{i:05d}.png',q.astype(np.uint8));return
    # iconos/buscador: nunca tocan a la doctora (salvo manos abajo)
    s=cv2.GaussianBlur(cv2.erode(o,np.ones((9,9))),(0,0),4)[...,None]
    cv2.imwrite(f'c/{i:05d}.png',(im*(1-s)+Q*s).astype(np.uint8))
def est(i):
    im=F(i);P=Z1[0];o=ov(i)
    g=lambda x:cv2.resize(cv2.cvtColor(x.astype(np.uint8),cv2.COLOR_BGR2GRAY),(360,640),interpolation=cv2.INTER_AREA)
    w=((o<.5)&(cv2.dilate(M(i),np.ones((15,15)))<10)).astype(np.uint8);w[760:]=0
    W=np.float32([[1,0,0],[0,1,0]])
    try:_,W=cv2.findTransformECC(g(im),g(P),W,cv2.MOTION_AFFINE,(3,60,1e-5),cv2.resize(w,(360,640),interpolation=0),5)
    except cv2.error:return np.full((2,3),np.nan,np.float32)
    W[:,2]*=2;return W
with ThreadPoolExecutor(4) as e:WS=np.stack(list(e.map(est,range(213))))
R0=WS.copy()
for i in range(210):
    q=R0[max(0,i-12):min(210,i+13)];WS[i]=np.nanmedian(q,0)
for i in range(4,206):WS[i]=WS[i-4:i+5].mean(0)
WS=WS.astype(np.float32);C=np.float32([360,500,1]);print('mov por cuadro px',abs(np.diff(WS[:210]@C,axis=0)).max(),'rango',(WS[:210]@C).min(0),(WS[:210]@C).max(0))
J=[(i,p[0]) for a,b,p in SH for i in range(a,b)]
with ThreadPoolExecutor(4) as e:list(e.map(job,J))
done={i for i,_ in J}
for i in range(1305):
    if i not in done:cv2.imwrite(f'c/{i:05d}.png',F(i))
