"""单进程本地推理。共享模型由互斥锁保护，服务不保存原图和 OCR 文本。"""
from pathlib import Path
from threading import Lock
from time import perf_counter
import cv2
import numpy as np
import zxingcpp
from rapidocr_onnxruntime import RapidOCR
from rules import classify

ROOT=Path(__file__).resolve().parent
cv2.setNumThreads(2)

def bounded(b,w,h,pad=0):
 x,y,X,Y=b
 return [max(0,round(x-pad)),max(0,round(y-pad)),min(w,round(X+pad)),min(h,round(Y+pad))]
def area(b):
 return max(0,b[2]-b[0])*max(0,b[3]-b[1])
def overlap(a,b):
 return area([max(a[0],b[0]),max(a[1],b[1]),min(a[2],b[2]),min(a[3],b[3])])
def unique(items):
 out=[]
 for row in sorted(items,key=lambda r:-area(r['box'])):
  if any(r['kind']==row['kind'] and overlap(row['box'],r['box'])>.77*area(row['box']) for r in out):continue
  out.append(row)
 return sorted(out,key=lambda r:(r['box'][1],r['box'][0]))

class Engine:
 def __init__(self):
  self.lock=Lock()
  self.ocr=RapidOCR(intra_op_num_threads=3,inter_op_num_threads=1,det_limit_side_len=960,
                    det_limit_type='max',text_score=.40,det_box_thresh=.42)
  buf=np.frombuffer((ROOT/'models'/'yunet.onnx').read_bytes(),np.uint8)
  self.face=cv2.FaceDetectorYN.create('onnx',buf,np.empty(0,np.uint8),(320,320),.72,.30,500)

 def extract(self,img,photo=False,enhance=False):
  H,W=img.shape[:2]
  lines=[];marks=[]
  # 重叠切片防止长截图等比缩小丢字，最后在原图坐标去重。
  def starts(n,lim):
   if n<=lim:return [0]
   return np.linspace(0,n-lim,int(np.ceil((n-lim)/(lim-160)))+1,dtype=int).tolist()
  L=1160 if enhance else 1560
  for y in starts(H,L):
   for x in starts(W,L):
    a=img[y:y+L,x:x+L]
    h,w=a.shape[:2]
    def box(b,p):
     return bounded([int(b[0])+x,int(b[1])+y,int(b[2])+x,int(b[3])+y],W,H,p)
    if not photo:
     ratio=min(3,max(1, (950 if enhance else 680)/max(w,h)))
     patch=cv2.resize(a,None,fx=ratio,fy=ratio,interpolation=cv2.INTER_CUBIC) if ratio>1 else a
     if enhance:
      gray=cv2.cvtColor(patch,cv2.COLOR_BGR2GRAY)
      gray=cv2.createCLAHE(2,(8,8)).apply(gray)
      patch=cv2.cvtColor(gray,cv2.COLOR_GRAY2BGR)
     res,_=self.ocr(patch,use_cls=True)
     for points,raw,conf in res or []:
      xx,yy=np.array(points).T/ratio
      lines.append((box([xx.min(),yy.min(),xx.max(),yy.max()],max(4,round(.18*np.ptp(yy)))),raw,float(conf)))
    for code in zxingcpp.read_barcodes(a):
     p=code.position
     coords=[p.top_left,p.top_right,p.bottom_right,p.bottom_left]
     xx=[v.x for v in coords]; yy=[v.y for v in coords]
     name='二维码' if 'QR' in str(code.format) else '条形码'
     marks.append(dict(kind=name,why='码图定位',box=box([min(xx),min(yy),max(xx),max(yy)],max(6,int(.08*max(np.ptp(xx),np.ptp(yy)))))))
    scale=min(1,940/max(w,h))
    small=cv2.resize(a,None,fx=scale,fy=scale) if scale<1 else np.ascontiguousarray(a)
    self.face.setInputSize(small.shape[1::-1])
    faces=self.face.detect(small)[1]
    for f in ([] if faces is None else faces):
     l,t,b,d=map(float,f[:4]/scale)
     marks.append(dict(kind='人脸',why='YuNet',score=round(float(f[-1]),3),
        box=box([l-.13*b,t-.27*d,l+1.13*b,t+1.10*d],3)))
  return lines,unique(marks)

 def run(self,img,scene='通用',words=(),enhance=False,raw=False):
  with self.lock:
   t=perf_counter()
   lines,marks=self.extract(img,scene=='照片',enhance)
   output=unique(classify(lines,3,words,scene)+marks)
   data=dict(marks=output,ms=round((perf_counter()-t)*1000),lines=len(lines))
   return (data,lines,marks) if raw else data
