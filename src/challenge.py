"""固定程序后新增的异版压力样本。每一对只改变像素质量；不参与规则调整。"""
import experiment as ex
from experiment import Image,ImageDraw,ImageFont,ImageFilter,cv2,np,Engine,assess,savejson,unique,classify
from pathlib import Path
import hashlib,io,json
folder=ex.out/'异版测试'
folder.mkdir(exist_ok=True)
records=[
 ('麻烦转告沈静怡','姓名','电话 177 0000 1281','手机号'),('姓名  桂南舟','姓名','考号  721069513','学号'),
 ('联系邮箱 fox23@example.net','邮箱','工号  600431','学号'),('我住在银杏巷三号楼','地址','收货人  叶小石','姓名'),
 ('快递放到望舒街3号楼','地址','取货码  85-360','取件码'),('袁冬青收','姓名','电话  133-0000-0031','手机号'),
 ('请联系沈同学','姓名','电子邮件 river@example.net','邮箱'),('研究生学号  62033109','学号','姓名  宋意','姓名'),
 ('送往春晖公寓301','地址','凭证码 045899','取件码'),('凭 8051 开柜','取件码','收件方  于星星','姓名'),
 ('邮寄地址  北桥街36号','地址','回电 166 0000 1309','手机号'),('证件号  AD301917','证件号','电邮 hi-2@example.net','邮箱'),
 ('持卡人  金陵','姓名','银行卡号  6200 0000 0000 0123','疑似卡号'),('转交许老师','姓名','座机  029-80000000','座机'),
 ('学生编号  280511','学号','验证代码 4798','取件码'),('联系我  15100000201','手机号','院系邮箱 a07@example.net','邮箱'),
 ('收货地  竹影里12幢','地址','物流单号  127805625','运单号'),('报到人  江若心','姓名','准考证号  11880351','学号'),
 ('学生姓名  莫向南','姓名','微信号  bamboo_809','账号'),('请转交给简晴','姓名','寄往明德街3号','地址'),
 ('学籍号  41000689','学号','联系方式  15200008881','手机号'),('请寄至晓风苑八幢','地址','提货码  8110','取件码'),
 ('订单编号  11890023','运单号','联络邮箱 lake8@example.net','邮箱'),('取件口令是 7235','取件码','签收人  曹月','姓名'),
 ('我叫了两杯茶','','凭票领取纪念品',''),('交给我处理','','课号  76022166',''),('送到时间不确定','','商品编码  33-540-081',''),
 ('2026/05/02','','会议室  2710',''),('本次取件人数 28','','姓名填写规范',''),('明天我住校','','送往展厅的路上',''),
 ('开柜时间  12:09','','日期  2026.03.28',''),('寄到以后请签字','','我叫车去学校','')]
def create(i,r):
 im=Image.new('RGB',(760,502),'#faf7f2');d=ImageDraw.Draw(im)
 d.rectangle((0,0,24,502),fill='#305250')
 d.text((65,40),'便签 / 第%02d页'%(i+1),fill='#305250',font=ex.font(26,True))
 d.line((65,102,708,102),fill='#305250',width=2)
 a={'targets':[],'safe':[]}
 for j,(s,k) in enumerate([(r[0],r[1]),(r[2],r[3]),('周末再核对一次','')]):
  f=ImageFont.truetype(str(ex.fontdir/('simsun.ttc' if i%2 else 'simhei.ttf')),18+(i%4)*3)
  xy=(70+8*(i%4),156+j*98);d.text(xy,s,font=f,fill='#182830')
  a['targets' if k else 'safe'].append(dict(kind=k,text=s,box=list(d.textbbox(xy,s,font=f))))
 return im,a
if __name__=='__main__':
 e=Engine();allrows=[]
 for i,r in enumerate(records):
  im,a=create(i,r)
  small=im.resize((262,173),Image.Resampling.LANCZOS).resize(im.size,Image.Resampling.BILINEAR)
  buf=io.BytesIO();small.save(buf,'JPEG',quality=22);buf.seek(0)
  for suffix,photo in [('清晰',im),('降质',Image.open(buf).convert('RGB'))]:
   name=f'T{i+1:02}'+suffix
   photo.save(folder/(name+'.png'))
   result,lines,marks=e.run(np.asarray(photo)[:,:,::-1].copy(),raw=True)
   perfect=unique(classify([(x['box'],x['text'],1.) for x in a['targets']+a['safe']]))
   allrows.append(dict(id=name,**a,lines=lines,actual=result,score=assess(a,result['marks']),ref=assess(a,perfect)))
  if i%8==7:print(i+1,flush=True)
 savejson('异版测试/明细.json',allrows)
 summary={}
 for j in range(3):
  rows=allrows[j%2::2];k='ref' if j==2 else 'score'
  val={n:sum(r[k][n] for r in rows) for n in ['n','tp','fp','fn','full','positive','clean','safe','harm']}
  val['negative_fp_images']=sum(r[k]['fp']>0 and not r[k]['n'] for r in rows)
  summary[['清晰','降质','真值替代'][j]]=val
 summary['rules_sha256']=hashlib.sha256((ex.base/'rules.py').read_bytes()).hexdigest()
 savejson('异版测试/汇总.json',summary);print(summary)
