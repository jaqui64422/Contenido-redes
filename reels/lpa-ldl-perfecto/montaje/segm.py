import cv2,sys,numpy as np,mediapipe as mp,os
from mediapipe.tasks.python import vision,BaseOptions
s=vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path='seg.tflite'),output_confidence_masks=True))
os.makedirs('m',exist_ok=True);k=int(sys.argv[1])
for i in range(k,1305,4):
    im=cv2.imread(f'f/{i+1:05d}.jpg')
    a=1-np.squeeze(s.segment(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(im,cv2.COLOR_BGR2RGB))).confidence_masks[0].numpy_view())
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32)/255
    cv2.imwrite(f'm/{i:05d}.png',(np.clip((cv2.ximgproc.guidedFilter(g,a.astype(np.float32),8,1e-4)-.12)/.76,0,1)*255).astype(np.uint8))
