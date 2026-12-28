import cv2,numpy as np
def S(a,b):
    o=np.zeros((1280,720),np.float32);o[a:b]=1
    return cv2.GaussianBlur(cv2.erode(o,np.ones((9,9))),(0,0),4)[...,None]
def icon(i):
    o=np.zeros((1280,720),np.float32);o[140:405,480:]=1
    if i<92:o[250:392]=1
    return cv2.GaussianBlur(cv2.erode(o,np.ones((9,9))),(0,0),4)[...,None]
ref=cv2.dilate((cv2.imread('m/00084.png',0)>90).astype(np.uint8),np.ones((41,41)))
refs=[cv2.dilate(((lambda k:cv2.morphologyEx(k,cv2.MORPH_OPEN,np.ones((25,25))))((cv2.imread(f'm/{q:05d}.png',0)>150).astype(np.uint8)*255)),np.ones((21,21))) for q in(84,84)]
for i in [*range(82,213),*range(742,923)]:
    M=cv2.imread(f'm/{i:05d}.png',0);im=cv2.imread(f'f/{i+1:05d}.jpg').astype(np.float32);Q=np.load(f'c/{(100 if 89<=i<100 else i):05d}.npy').astype(np.float32)
    if i<213:
        s=S(425,775);B,G,R_=cv2.split(im)
        pur=((B>G+9)&(R_>G+3)).astype(np.uint8);pur[600:,:400]=0;pur[775:]=0
        pur=cv2.morphologyEx(pur,cv2.MORPH_OPEN,np.ones((5,5)))
        near=cv2.dilate(pur,np.ones((21,21)))>0
        T=(pur>0)|(near&(im.min(2)>150)&(im.max(2)-im.min(2)<40))
        M[cv2.dilate(T.astype(np.uint8),np.ones((5,5)))>0]=0
        if i<98 or i>=195:
            z=refs[0 if i<98 else 1];M[:(775 if i<98 else 690)]=np.minimum(M,z)[:(775 if i<98 else 690)]
        M[:575][ref[:575]==0]=0
        k=cv2.morphologyEx((M>90).astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(2,(15,15)))
        n,l,st,_=cv2.connectedComponentsWithStats(k);k=cv2.dilate((l==1+np.argmax(st[1:,4])).astype(np.uint8),np.ones((9,9)));M[:775][k[:775]==0]=0
    else:s=S(315,600)
    e=cv2.GaussianBlur(cv2.erode(M,np.ones((3,3))),(0,0),.8)[...,None]/255.
    k=icon(i);r=im*(1-k)+Q*k
    r=r*(1-s)+(im*e+Q*(1-e))*s
    cv2.imwrite(f'c/{i:05d}.png',r.astype(np.uint8));cv2.imwrite(f'm/{i:05d}.png',M)
ids=[86,88,89,90,91,92,93,94,96,98,100,102,150,154,160,172,197,200,201,202,203,204,205,206]
R=[cv2.imread(f'c/{i:05d}.png')[380:780,:660] for i in ids]
cv2.imwrite('rr.jpg',np.hstack([cv2.imread(f'm/{q:05d}.png') for q in(80,84,208,210)])[300:900]);cv2.imwrite('cc.jpg',cv2.resize(np.vstack([np.hstack(R[j:j+6]) for j in range(0,24,6)]),None,fx=.55,fy=.55,interpolation=3))
