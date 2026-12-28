import cv2,sys,numpy as np,mediapipe as mp,os
from mediapipe.tasks.python import vision,BaseOptions
S=vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path='seg.tflite'),output_confidence_masks=True))
os.makedirs('m',exist_ok=True);k=int(sys.argv[1])
for i in [q for q in [*range(82,213),*range(742,923)] if q%4==k]:
    im=cv2.imread(f'c/{i:05d}.png')
    a=1-np.squeeze(S.segment(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(im,cv2.COLOR_BGR2RGB))).confidence_masks[0].numpy_view())
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32)/255
    M=(np.clip((cv2.ximgproc.guidedFilter(g,a.astype(np.float32),8,1e-4)-.12)/.76,0,1)*255).astype(np.uint8)
    n,l,st,_=cv2.connectedComponentsWithStats((M>90).astype(np.uint8));b=1+np.argmax(st[1:,4])
    M=(M*(cv2.dilate((l==b).astype(np.uint8),np.ones((7,7)))>0)).astype(np.uint8)
    o=np.zeros((1280,720),np.float32)
    if i<213:o[425:735]=1
    else:o[315:600]=1
    s=cv2.GaussianBlur(cv2.erode(o,np.ones((9,9))),(0,0),4)[...,None]
    e=cv2.GaussianBlur(cv2.erode(M,np.ones((3,3))),(0,0),.8)[...,None]/255.
    Q=np.load(f'c/{i:05d}.npy').astype(np.float32)
    r=im*(1-s)+(im*e+Q*(1-e))*s
    cv2.imwrite(f'c/{i:05d}.png',r.astype(np.uint8));cv2.imwrite(f'm/{i:05d}.png',M)
