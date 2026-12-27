"""python experiment.py 从零生成样本、推理并评分。--score 只从已有记录复算。"""
import sys,random,json,platform,statistics,io
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import qrcode
import numpy as np
from engine import Engine,area,overlap,unique,cv2
from rules import classify
from collections import Counter
base=Path(__file__).resolve().parent
out=base.parent/'05 实验'
pics=out/'样本'
pics.mkdir(exist_ok=True,parents=True)
fontdir=Path('C:/Windows/Fonts')
def font(size,b=False):
 return ImageFont.truetype(str(fontdir/('msyhbd.ttc' if b else 'msyh.ttc')),size)
def savejson(name,obj):
 (out/name).write_text(json.dumps(obj,ensure_ascii=False,indent=1),encoding='utf-8')
def loadjson(name):return json.loads((out/name).read_text(encoding='utf-8'))
def sample(i):
 r=random.Random(2217+i)
 name=r.choice(['江星遥','孟小夏','林树','许知秋','苏新月','谢语','谭可心'])
 number=f'19{r.randrange(10)}0000{9000+i:04}'
 addr=f'映月路{i+20}号晴山苑{1+i%8}栋'
 sid='2601'+str(310000+i)
 mail=f'test{i}@example.org'
 code=f'{7038+i}'
 kind='聊天' if i<50 else '快递' if i<90 else '校园' if i<120 else '资料' if i<150 else '图码' if i<180 else '负例'
 title,fields,normal={
 '聊天':('聊天记录',[(r.choice(['我叫','请交给','联系人：'])+name,'姓名'),(r.choice(['请发到','我的邮箱：',''])+mail,'邮箱'),(r.choice(['可以打','电话 ',''])+number,'手机号')],['明天有空吗？','好的，周五再见']),
 '快递':('包裹已送达',[('收件人：'+name,'姓名'),(r.choice(['地址：','送到','寄到'])+addr,'地址'),(r.choice(['取件码：'+code,'凭'+code+'取件','凭码'+code+'领取']),'取件码')],['商品  帆布袋','实付  38.80 元']),
 '校园':('选课信息',[(r.choice(['学号：','校园编号','学生证编号'])+sid,'学号'),('姓名：'+name,'姓名')],['课号  33120276','课程  线性代数','周四  第三节']),
 '资料':('个人资料',[(name+' 同学  '+number,'手机号'),('邮箱：'+mail,'邮箱'),('住址：'+addr,'地址')],['状态  已认证','剩余积分  1280']),
 '图码':('自助取件',[('运单号：SF'+sid,'运单号')],['请在有效期内取件','取件时间  09:30']),
 '负例':('消费清单',[],['商品编号  83100222','日期  2026-12-08','凭学生证入场','总计  86.00 元',r.choice(['我叫了一份外卖','订单已送到','请到楼下取件','会议室3楼'])])
 }[kind]
 q=i%5;dark=q==3
 W,H=760,502
 img=Image.new('RGB',(W,H),'#172334' if dark else '#eef2f9')
 d=ImageDraw.Draw(img)
 fg='#f3f7ff' if dark else '#182339'
 d.rounded_rectangle((20,18,W-20,H-18),20,fill='#29364d' if dark else '#ffffff')
 d.text((50,40),title,font=font(32,True),fill=fg)
 d.text((494,50),'模拟数据   /   '+str(i+1).zfill(3),font=font(20),fill='#7e91b5')
 d.line((50,102,W-50,102),fill='#8999bc')
 truth=[]; safe=[]
 rows=fields+[(s,'') for s in normal]
 if kind!='聊天':r.shuffle(rows)
 for j,(s,k) in enumerate(rows):
  f=font(r.randint(23,32))
  x,y=r.randint(49,85),125+j*68
  if kind=='聊天':
   x=70 if j%2==0 else int(W-70-f.getlength(s))
   d.rounded_rectangle((x-12,y-7,x+f.getlength(s)+14,y+46),9,fill=('#354862' if dark else ('#d8f8eb' if j%2 else '#eef2fc')))
  d.text((x,y),s,font=f,fill=fg)
  b=list(d.textbbox((x,y),s,font=f))
  (truth if k else safe).append(dict(kind=k,box=b,text=s))
 if kind=='图码':
  qr=qrcode.QRCode(box_size=6,border=2);qr.add_data('DEMO-'+sid);qr.make()
  chip=qr.make_image().convert('RGB')
  img.paste(chip,(492,213));truth.append(dict(kind='二维码',box=[504,225,480+chip.width,201+chip.height],text=''))
 if q==1:
  img=img.resize((380,251),Image.Resampling.LANCZOS).resize((W,H),Image.Resampling.BILINEAR)
 elif q==2:img=img.filter(ImageFilter.GaussianBlur(1.65))
 elif q==4:
  buf=io.BytesIO();img.save(buf,'JPEG',quality=14);buf.seek(0);img=Image.open(buf).convert('RGB')
 return img,dict(id=f'{i+1:03}',scene=kind,quality=['原图','缩小再放大','模糊','深色','压缩'][q],targets=truth,safe=safe)
def make():
 anno=[]
 for i in range(200):
  im,a=sample(i);im.save(pics/(a['id']+'.png'));anno.append(a)
 savejson('标注.json',anno)
def assess(a,marks):
 # 同类且标注覆盖超过一半，按交集占真值比贪心一对一配对
 truth=a['targets']
 candidates=sorted([(overlap(t['box'],m['box'])/area(t['box']),j,k) for j,t in enumerate(truth) for k,m in enumerate(marks) if m['kind']==t['kind']],reverse=True)
 matched=set();used=set()
 for val,j,k in candidates:
  if val>=.5 and j not in matched and k not in used:
   matched.add(j);used.add(k)
 mask=np.zeros((502,760),np.uint8)
 for m in marks:
  x,y,X,Y=m['box'];mask[y:Y,x:X]=1
 def covered(t):
  x,y,X,Y=t['box'];return float(mask[y:Y,x:X].mean())
 full=sum(covered(t)==1 for t in truth)
 return dict(tp=len(matched),fp=len(marks)-len(used),fn=len(truth)-len(matched),n=len(truth),full=full,
             clean=int(bool(truth) and full==len(truth)),positive=int(bool(truth)),safe=len(a['safe']),
             harm=sum(covered(t)>.1 for t in a['safe']),miss=[t['kind'] for t in truth if covered(t)<1])
def analyze():
 records=loadjson('逐图推理.json')
 ann=loadjson('标注.json')
 assert len(ann)==len(records)==200
 rows=[]
 for a,z in zip(ann,records):
  assert a['id']==z['id']
  row={k:a[k] for k in ('id','scene','quality')}
  for stage in range(1,4):
   pred=unique(classify(z['lines'],stage)+z['marks'])
   row['ABC'[stage-1]]=assess(a,pred)
   if stage==3:assert pred==z['result']['marks']
  perfect=[(f['box'],f['text'],1.) for f in a['targets']+a['safe'] if f['text']]
  row['D']=assess(a,unique(classify(perfect)+z['marks']))
  row['ms']=z['result']['ms'];rows.append(row)
 def calc(rs,s):
  val={k:sum(r[s][k] for r in rs) for k in ('tp','fp','fn','n','full','clean','positive','safe','harm')}
  t=val['tp'];p=t/max(1,t+val['fp']);r=t/max(1,val['n'])
  times=sorted(i['ms'] for i in rs)
  return dict(**val,P=round(100*p,2),R=round(100*r,2),F1=round(200*p*r/max(.0001,p+r),2),avg=round(statistics.mean(times),1),median=statistics.median(times),p95=times[int(np.ceil(.95*len(times)))-1])
 summary={s:calc(rows,s) for s in 'ABCD'}
 for k in ['quality','scene']:
  summary[k]={cat:calc([r for r in rows if r[k]==cat],'C') for cat in dict.fromkeys(a[k] for a in rows)}
 savejson('逐图评分.json',rows);savejson('汇总.json',summary)
 print(summary['C'])
def run():
 e=Engine()
 def read(f):return cv2.imdecode(np.fromfile(f,dtype=np.uint8),cv2.IMREAD_COLOR)
 e.run(read(pics/'001.png'))
 rows=[]
 for a in loadjson('标注.json'):
  data,lines,marks=e.run(read(pics/(a['id']+'.png')),raw=True)
  rows.append(dict(id=a['id'],lines=lines,marks=marks,result=data))
  if len(rows)%20==0:print(len(rows),data['ms'],flush=True)
 savejson('逐图推理.json',rows)
 astronaut=read(out/'astronaut.png')
 face={}
 for w in [512,256,128,96,64]:
  face[str(w)]=e.run(cv2.resize(astronaut,(w,w),interpolation=cv2.INTER_AREA),'照片')
 savejson('人脸单例.json',face)
 import importlib.metadata as md
 savejson('环境.json',dict(platform=platform.platform(),cpu=platform.processor(),python=platform.python_version(),packages={n:md.version(n) for n in ['rapidocr-onnxruntime','onnxruntime','opencv-python','numpy','Pillow','zxing-cpp','qrcode']}))
if __name__=='__main__':
 if '--score' not in sys.argv:
  make();run()
 analyze()
