"""可解释的逐行规则和字符 n-gram 最近样例分类器。所有矩形均为原图的左上、右下坐标。"""
import math,re,unicodedata
from collections import Counter

patterns=[
 ('身份证',r'(?<!\d)\d{6}(?:19|20)\d{2}[01]\d[0-3]\d\d{3}[\dXx](?!\d)'),
 ('手机号',r'(?<!\d)(?:\+?86[- ]?)?1[3-9]\d[- ]?[\d*]{4}[- ]?\d{4}(?!\d)'),
 ('邮箱',r'[\w.+\-]+@[\w\-]+(?:\.[\w\-]+)+'.replace(r'\w','a-zA-Z0-9_')),
 ('疑似卡号',r'(?<!\d)(?:\d[ -]?){15,18}\d(?!\d)'),
 ('座机',r'0\d{2,3}-\d{7,8}'),
]
labels=[
 ('姓名','收件人|收货人|姓名|联系人|寄件人|收件方|发件人|真实姓名|学生姓名|户名|持卡人|昵称|用户名'),
 ('地址','地址|住址|收货地|收件地|所在地|详细住址|家庭住址|居住地|派送至'),
 ('手机号','手机号?|联系电话|联系方式|电话|热线|联系号码'),
 ('邮箱','邮箱|邮件地址|电邮|Email'),
 ('学号','学号|考号|校园卡号|工号|学籍号|准考证号|学生编号'),
 ('证件号','证件号|身份证|护照号|驾驶证|社保卡号'),
 ('取件码','取件码|提货码|验证码|取货码|核销码|提取码|取件密码|动态码'),
 ('账号','微信号|微信ID|QQ号?|银行卡号|账号|卡号'),
 ('运单号','订单号|快递单号|物流单号|运单号|订单编号'),
 ('成绩','成绩|分数|总分|绩点'),
 ('车牌','车牌号?|车号')]
# 对短句保留语境，数字及字母折叠；样例来自手写短句，不从测试集读取。
examples={
 '地址':'送到青松小区五号楼|送到海棠路99号|我住星辰花园3幢|我家在南门街8号|寄到青山街1栋|送至风华路12号|住在山水小区二期|送到东园公寓4楼|陕西省西安市长安区学府路1号|北京市东城区东长安街9号|海景小区3栋208室|我住在云海公寓6号楼',
 '学号':'我的校园编号是12345|我的学生证号是1234|校园编号1234|学生证编号12345|我的校园卡是123456|学籍编号12345',
 '姓名':'我叫王嘉林|我的名字是林思雨|签收人张云|请找王先生|收货请找李女士|我是刘雨晨|请交给张同学|由林同学签收|接收人林小宇|找李同学领取',
 '取件码':'凭码1234领取|凭12345取件|凭码12-345取货|凭123456领取|取货凭证12345|取件凭证234|取件口令是12345|用12345开柜|凭1234开柜',
 '普通':'订单已送到|包裹已签收|我叫了一份外卖|请到楼下取件|寄到哪里|我在图书馆|下午取件|您的包裹已到达|会议室3楼|商品编号12345|已付款123.00元|课程编号1234|在读学生|用餐人数123|取货时间12点|今日营业|已领取|取件通知|凭学生证入场|下课后到校门口集合|快递已送达|教学楼1号楼|在校学生人数123人'}
def normalize(s):
 return re.sub('[\\s:：，。,.！!？?]','',unicodedata.normalize('NFKC',s)).lower()
def features(s):
 s=re.sub('[a-z]+','@',re.sub('[0-9]+','#',normalize(s)))
 return Counter([c for c in s]+[s[i:i+2] for i in range(len(s)-1)]*2)
bank=[(k,features(s)) for k,v in examples.items() for s in v.split('|')]
def infer(s):
 # 将连续数字压缩为同一符号会使日期和取件码接近。只有带取件语境才接受此类别。
 if re.search(r'(?:19|20)\d\d[-/.年]\d{1,2}[-/.月]\d{1,2}',s):return None
 if re.match(r'^(?:我叫|我名叫|请交给|请转交给|我姓|签收人|请联系)[\u4e00-\u9fff]{2,4}[。，！!]?$',s) and not re.search('叫了|叫车|联系我|交给我',s):return '姓名'
 if re.search(r'(?:送至|寄到|寄往|送到|住在|送往|住址|我住).{1,24}(?:小区|公寓|街|路|村|苑|楼|幢|栋|巷|号院)',s):return '地址'
 v=features(s)
 def cosine(w):
  return sum(n*w[c] for c,n in v.items())/math.sqrt(max(1,sum(n*n for n in v.values())*sum(n*n for n in w.values())))
 score,kind=max((cosine(w),k) for k,w in bank)
 if kind=='取件码' and not re.search(r'取|凭|码|柜|领|口令',s):return None
 if score<.49 or kind=='普通' or (kind in ('学号','取件码') and not re.search(r'\d{2}',s)): return None
 return kind

def judge(raw,stage=3,keywords=(),scene='通用'):
 s=normalize(raw)
 # 归一化标点时保留网址中的点
 s=re.sub(r'\s','',unicodedata.normalize('NFKC',raw))
 if not s:return
 if any(normalize(w) and normalize(w) in normalize(s) for w in keywords):
  return '自定义词','词库匹配'
 for k,p in patterns:
  if re.search(p,s):return k,'格式匹配'
 if stage>=2:
  for k,p in labels:
   m=re.search('(?:'+p+r')(?:号码|号|是|为)?[:：=]?(.*)$',s,re.I)
   if not m:continue
   v=m[1].strip(':：-')
   if k=='姓名' and (not re.search('[\u4e00-\u9fffA-Za-z·]{2}',v) or v in ('信息','签字','填写')): continue
   if k in ('取件码','手机号','学号','证件号','运单号','成绩') and not re.search(r'\d{2}',v):continue
   if k=='成绩' and scene!='校园':continue
   if k=='地址' and ('邮箱' in s or '邮件' in s):continue
   if len(v)>=2:return k,'字段关联'
  if re.search(r'[\u4e00-\u9fa5]{2,}(省|市|区|县|街道).{2,}(镇|村|路|街|巷|号|栋|楼|室)',s): return '地址','地名结构'
  if scene=='校园' and re.fullmatch(r'\d{8,13}',s):return '疑似学号','校园模式'
  if scene=='快递' and re.fullmatch(r'\d{1,3}[-—]\d{1,3}[-—]\d{2,6}',s):return '取件码','快递模式'
  if scene=='聊天' and re.search(r'(?:加我|微信|vx|V信)[:：]?[a-zA-Z0-9_-]{5,}',s,re.I):return '账号','聊天模式'
 if stage>=3:
  k=infer(s)
  if k:return k,'短句相似度'
def classify(lines,stage=3,keywords=(),scene='通用'):
 out=[]
 for b,raw,conf in lines:
  result=judge(raw,stage,keywords,scene)
  if not result and stage>=2:
   # 双栏表单：标签和值被 OCR 拆开时，限定在同行最近邻。
   for left,label,_ in lines:
    if 0<=b[0]-left[2]<max(180,9*(b[3]-b[1])) and abs(sum(b[1::2])-sum(left[1::2]))<.8*(b[3]-b[1]) and any(re.fullmatch(p,normalize(label)) for _,p in labels):
     if any(left[2]<c[0]<b[0] and abs(c[1]-b[1])<(b[3]-b[1])*.45 for c,_,_ in lines):continue
     result=judge(label+':'+raw,2,keywords,scene)
     if result:break
  if result:out.append(dict(box=b,kind=result[0],why=result[1],score=round(conf,3)))
 return out
