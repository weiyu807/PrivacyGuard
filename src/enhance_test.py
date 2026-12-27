"""对同一批降质图检查增强选项，不改变主实验数据。"""
import experiment as ex
import numpy as np
from PIL import Image
if __name__=='__main__':
 allrows=ex.loadjson('异版测试/明细.json')
 e=ex.Engine();rows=[]
 for a in allrows[1::2]:
  im=np.array(Image.open(ex.out/'异版测试'/(a['id']+'.png')).convert('RGB'))[:,:,::-1].copy()
  z=e.run(im,enhance=True)
  rows.append(dict(id=a['id'],old=a['score'],new=ex.assess(a,z['marks']),before_ms=a['actual']['ms'],after=z))
 ex.savejson('异版测试/增强对照.json',rows)
 for key in ['old','new']:
  print({k:sum(r[key][k] for r in rows) for k in ['full','tp','fp','clean','harm']})
 print('ms',sum(r['before_ms'] for r in rows)/32,sum(r['after']['ms'] for r in rows)/32)
