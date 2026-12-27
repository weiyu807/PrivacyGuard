from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import qrcode
web=Path(__file__).parent/'web'
def f(sz,b=False):return ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd' if b else '')+'.ttc',sz)
def txt(x,y,s,sz,col='#182444',b=False):d.text((x,y),s,fill=col,font=f(sz,b))
def rect(x,y,w,h,col,r=24):d.rounded_rectangle((x,y,x+w,y+h),r,fill=col)
def qr(x,y):
 q=qrcode.QRCode(box_size=7,border=2);q.add_data('DEMO-ONLY-6028');q.make()
 im.paste(q.make_image().convert('RGB'),(x,y))
im=Image.new('RGB',(940,770),'#ecf0f8')
d=ImageDraw.Draw(im)
rect(26,26,888,718,'#ffffff',32)
rect(26,26,888,155,'#2152bf',32)
rect(26,116,888,65,'#2152bf',0)
txt(72,59,'包裹已到站',46,'white',True)
txt(74,121,'星港校园站    /    仅供演示',23,'#c9defb')
for j in range(4):
 d.line((660+j*46,162,730+j*46,47),fill='#3568db',width=24)
txt(75,222,'取件码：46-09-238',38,b=True)
txt(76,303,'请于今晚 20:00 前取走包裹',25,'#617097')
qr(661,208)
d.line((74,415,860,415),fill='#dae2f0',width=3)
txt(76,450,'收件人：杨知夏',32)
txt(76,516,'联系电话：199 0000 0000',32)
txt(76,582,'收货地址：星河市云帆路16号研习楼',32)
txt(76,668,'物品  /  素描本 × 2                         已付款  ¥ 32.00',25,'#617097')
im.save(web/'parcel.png')
im=Image.new('RGB',(860,730),'#eef3fa');d=ImageDraw.Draw(im)
txt(320,32,'课程资料群',35,b=True)
for i,(x,s) in enumerate([(50,'实验报告发到哪个邮箱？'),(227,'请发到 lab32@example.org'),(50,'学号：2026000312'),(300,'收到，周五提交就行。'),(50,'姓名：夏星河')]):
 y=125+i*118
 rect(x,y,round(f(32).getlength(s))+54,82,'#fff' if x==50 else '#c6ece0',18)
 txt(x+25,y+17,s,32)
im.save(web/'chat.png')
im=Image.new('RGB',(860,710),'#143c3e');d=ImageDraw.Draw(im)
txt(61,44,'选课确认单',42,'white',True)
txt(600,62,'课程示例',25,'#95dccc')
rect(46,151,768,513,'#f4faf7')
for i,s in enumerate(['姓名：林映月','学号：2600134567','课程：人工智能概论','上课地点：第三教学楼','邮箱：study13@example.org']):
 txt(90,187+91*i,s,32)
im.save(web/'study.png')
im=Image.new('RGBA',(256,256),(0,0,0,0));d=ImageDraw.Draw(im)
rect(2,2,251,251,'#5349e9',60)
d.polygon([(128,35),(208,64),(200,143),(173,188),(128,220),(80,186),(54,139),(48,64)],fill='white')
for x,y in [(83,89),(134,89),(83,140)]:rect(x,y,39,39,'#5349e9',8)
rect(134,140,39,39,'#2cc9ad',8)
im.save(web/'icon.ico',sizes=[(x,x) for x in (16,32,48,64,128,256)])
