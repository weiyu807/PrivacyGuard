"""从现有 JSON 生成离线复核页面。只含模拟样本，不读取用户图片。"""
from pathlib import Path
import json
out=Path(__file__).resolve().parent.parent/'05 实验'
def read(name):return json.loads((out/(name+'.json')).read_text(encoding='utf-8'))
def marks(ob):return [x['box']+[x['kind']] for x in ob]
def row(case,path,target,safe,det,score,lines,ms):
 return dict(case=case,path=path,gt=marks(target),ok=marks(safe),pred=marks(det),wrong=score['fp'],full=score['full'],harm=score['harm'],lines=[x[1] for x in lines],ms=ms)
sets={}
alt=read('异版测试/明细')
for i,title in enumerate(['异版 · 清晰','异版 · 降质']):
 sets[title]=[row(a['id'],'异版测试/'+a['id'],a['targets'],a['safe'],a['actual']['marks'],a['score'],a['lines'],a['actual']['ms']) for a in alt[i::2]]
ann=read('标注')
for prefix,label in [('初版/','开发 · 初版'),('','开发 · 修正后')]:
 sets[label]=[row(a['id']+' '+a['scene'],'样本/'+a['id'],a['targets'],a['safe'],z['result']['marks'],s['C'],z['lines'],z['result']['ms']) for a,z,s in zip(ann,read(prefix+'逐图推理'),read(prefix+'逐图评分'))]
html="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>隐迹 · 逐图复核</title>
<style>
body{background:#f3f5fa;color:#182443;margin:4vh auto;padding:0 3vw;max-width:1120px;font:15px/1.65 "Microsoft YaHei",sans-serif}h1{font-size:26px;margin:0}p{color:#63728a;margin:8px 0 20px}button,select{font:inherit;background:white;color:inherit;border:1px solid #dce2f2;margin:4px;padding:6px 14px;border-radius:9px;cursor:pointer}button:hover{color:#4c44cb}header{display:flex;align-items:center;flex-wrap:wrap;gap:6px}main{display:grid;grid-template-columns:minmax(0,2.4fr) minmax(230px,1fr);margin-top:18px;gap:18px}article,aside{background:white;border:1px solid #dfe6f1;padding:20px;border-radius:18px}canvas{width:100%}label{margin-right:12px;font-size:14px}input{accent-color:#6250e6}#numbers{background:#e9eaff;padding:12px 18px;border-radius:10px;color:#373088;margin:15px 0}h2{margin:0 0 12px;font-size:17px}#text{overflow-wrap:anywhere;font-size:14px;white-space:pre-line}#pos{margin-left:auto}small{color:#68738c}b{display:inline-block;margin:6px 10px 6px 0;color:#5245c5}@media(max-width:800px){main{display:block}aside{margin-top:12px}}
</style><h1>隐迹　/　逐图复核</h1><p>切换实验组可对照同一编号。紫色实线是软件判断，橙色虚线是应遮区域。按键盘左右键翻图。</p>
<header><select id="group"></select><select id="filter"><option>全部样本</option><option>存在遗漏</option><option>出现误报</option><option>无隐私样本</option></select><select id="sample"></select><small id="pos"></small><button id="prev">上一张</button><button id="next">下一张</button></header>
<div id="numbers"></div><main><article><canvas id="pic" width="760" height="502"></canvas><br>
<label style="color:#b65919"><input type="checkbox" id="gt" checked>应遮区域</label>
<label style="color:#563dd0"><input type="checkbox" id="pred" checked>预测区域</label>
<label style="color:#047463"><input type="checkbox" id="ok">应保留区域</label>
<label><input type="checkbox" id="hide">纯色覆盖模拟</label>
<p id="desc"></p></article>
<aside><h2>候选类别</h2><div id="labels"></div><h2>OCR 逐行结果</h2><div id="text"></div></aside></main>
<p>完整覆盖指所有预测框合在一起完全盖住标注矩形。误报按同类一对一匹配计数。以上均为模拟图，展示的是实测时保存的记录，勾选项只改变显示。请保持网页和样本目录相邻。</p>
<script>
const data=DATAHERE,$=s=>document.getElementById(s),c=$('pic').getContext('2d')
let pool=[],a,im
function options(id,list){$(id).replaceChildren(...list.map(s=>new Option(s,s)))}
options('group',Object.keys(data))
function change(){
 let all=data[$('group').value],f=$('filter').selectedIndex
 pool=all.filter(r=>[true,r.full<r.gt.length,r.wrong>0,!r.gt.length][f])
 options('sample',pool.map(r=>r.case))
 const sum=fn=>all.reduce((n,r)=>n+fn(r),0)
 $('numbers').textContent='本组 '+all.length+' 张　　目标完整覆盖 '+sum(r=>r.full)+' / '+sum(r=>r.gt.length)+'　　含隐私图片全部遮住 '+sum(r=>r.gt.length&&r.full===r.gt.length)+' / '+sum(r=>r.gt.length>0)+'　　误报框 '+sum(r=>r.wrong)+' 个'
 if(a){let j=pool.findIndex(r=>r.case.slice(0,3)===a.case.slice(0,3));if(j>=0)$('sample').selectedIndex=j}
 load()
}
function load(){
 a=pool[$('sample').selectedIndex];c.clearRect(0,0,760,502)
 $('pos').textContent=($('sample').selectedIndex+1)+' / '+pool.length
 $('labels').replaceChildren();$('text').textContent='';im=null
 if(!a){$('desc').textContent='这一组没有符合筛选条件的样本。';return}
 $('text').textContent=a.lines.join('\\n')
 $('desc').textContent='本图覆盖 '+a.full+' / '+a.gt.length+' 处，误报 '+a.wrong+' 个，误遮普通区域 '+a.harm+' 处，推理 '+a.ms+' 毫秒。'
 for(let b of a.pred){let n=document.createElement('b');n.textContent=b[4];$('labels').append(n)}
 if(!a.pred.length)$('labels').textContent='没有标出候选区域'
 im=new Image();im.onload=draw;im.src=a.path+'.png'
}
function draw(){
 if(!im?.naturalWidth)return
 c.drawImage(im,0,0)
 for(let [id,col] of [['ok','#068d76'],['pred','#6236e0'],['gt','#e66c18']]){
  c.lineWidth=2;c.setLineDash(id==='gt'?[6,3]:[]);c.strokeStyle=col
  for(let [x,y,X,Y] of a[id]){
   if(id==='pred'&&$('hide').checked){c.fillStyle='#20243b';c.fillRect(x,y,X-x,Y-y)}
   if($(id).checked)c.strokeRect(x,y,X-x,Y-y)
  }
 }
}
function step(n){if(pool.length){$('sample').selectedIndex=($('sample').selectedIndex+pool.length+n)%pool.length;load()}}
$('prev').onclick=()=>step(-1);$('next').onclick=()=>step(1)
document.onkeydown=e=>{if(e.target.tagName!=='SELECT'&&['ArrowLeft','ArrowRight'].includes(e.key))step(e.key==='ArrowLeft'?-1:1)}
$('sample').onchange=load;$('group').onchange=$('filter').onchange=change
for(let id of ['gt','ok','pred','hide'])$(id).onchange=draw
change()
</script></html>"""
(out/'双击查看实验结果.html').write_text(html.replace('DATAHERE',json.dumps(sets,ensure_ascii=False).replace('<','\\u003c')),encoding='utf8')
