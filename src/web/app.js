'use strict';
const $=id=>document.getElementById(id), $$=q=>Array.from(document.querySelectorAll(q))
const paths={
 scan:'M3 8V5Q3 3 5 3H8 M16 3H19Q21 3 21 5V8 M3 16V19Q3 21 5 21H8 M16 21H19Q21 21 21 19V16 M3 12H21 M8 8H16M8 16H16',
 stack:'M2 7L12 2 22 7 12 12Z M2 12L12 17 22 12M2 17L12 22 22 17',
 chart:'M3 3V21H21M8 16V11M13 16V5M18 16V8',shield:'M12 2L21 6V12Q21 18 12 22Q3 18 3 12V6Z M8 12L11 15 16 9',
 tune:'M3 6H8M12 6H21M3 18H13M17 18H21M8 4H12V8H8ZM13 16H17V20H13ZM3 12H4M8 12H21M4 10H8V14H4Z',
 help:'M22 12A10 10 0 1 1 2 12A10 10 0 1 1 22 12 M9 9C9 5 16 5 15 9Q15 10 12 12V13M12 17h.1',
 moon:'M21 14A9.6 9.6 0 0 1 10 3A9.6 9.6 0 1 0 21 14Z',plus:'M5 12H19M12 5V19',down:'M6 9L12 15 18 9',
 image:'M5 3H19Q21 3 21 5V19Q21 21 19 21H5Q3 21 3 19V5Q3 3 5 3M3 17L9 11 13 15 17 11 21 15 M15 7H15.5',
 copy:'M10 8H19Q21 8 21 10V19Q21 21 19 21H10Q8 21 8 19V10Q8 8 10 8 M15 5V3H3V15H5',
 box:'M12 2L21 7V17L12 22 3 17V7Z M3 7L12 12 21 7 M12 12V22 M7.5 4.5L16.5 9.5',next:'M9 5L16 12 9 19',
 chat:'M6 4H18Q21 4 21 7V15Q21 18 18 18H10L4 22V18Q2 17 2 15V8Q2 4 6 4M7 10H16M7 14H12',
 book:'M3 4Q8 3 12 6Q16 3 21 4V20Q16 19 12 21Q8 19 3 20Z M12 6V21',
 back:'M20 12H4M11 5L4 12 11 19',cursor:'M4 3L11 21 13 13 21 11Z',draw:'M3 8V3H8M16 3H21V8M3 16V21H8M16 21H21V16M8 12H16M12 8V16',
 trash:'M3 6H21M6 6L7 21H17L18 6M9 6V3H15V6M10 10V17M14 10V17',undo:'M4 4V10H10M4 10Q8 4 15 6Q24 9 18 19',redo:'M20 4V10H14M20 10Q16 4 9 6Q0 9 6 19',
 split:'M12 2V22M8 5H3V19H8M16 5H21V19H16',eye:'M2 12Q12 -3 22 12Q12 27 2 12 M15 12A3 3 0 1 1 9 12A3 3 0 1 1 15 12',
 refresh:'M20 4V10H14M20 10A8.5 8.5 0 1 0 20 16',save:'M3 16V21H21V16M12 3V16M7 11L12 16 17 11'
}
$$('[data-i]').forEach(n=>n.innerHTML='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linejoin="round" stroke-linecap="round" stroke-width="1.85"><path d="'+paths[n.dataset.i]+'"/></svg>')
const key=location.hash.slice(1),api=(path,body)=>fetch('/api/'+path,{headers:{'X-Session':key},method:body?'POST':'GET',body})
let notice,waiting,connected=false
function msg(s){$('toast').textContent=s;$('toast').hidden=false;clearTimeout(notice);notice=setTimeout(()=>$('toast').hidden=true,3600)}
async function ping(){
 try{const r=await (await api('status')).json()
 connected=r.state==='ready';$('status').textContent=connected?'本地引擎就绪':r.error?'加载异常':'模型加载中'
 $('status').title=r.error||'仅在当前设备分析';$('status').classList.toggle('bad',!!r.error)
 }catch{$('status').classList.add('bad');$('status').textContent='连接中断，请重新启动'}
 clearTimeout(waiting);waiting=setTimeout(ping,connected?23000:2000)
}
ping()
const scenes={'通用':'检查敏感文字、人脸、二维码和条形码。','聊天':'在通用模式基础上，额外匹配社交账号。','快递':'增加分段取件码识别，例如 12-03-526。','校园':'还会提示独立的长学号和带标签的成绩。','照片':'仅检测人脸及码图，跳过文字与词库。'}
let config={scene:'通用',words:'',boost:false},mode='通用',page='home',queue=[],current,processing=false,focus=-1,zoom=1,ratio=1,view='mark',tool='select',split=.5,drag,space=false
const stage=$('stage'),paper=$('paper'),canvas=$('canvas'),clamp=(x,a,b)=>Math.max(a,Math.min(x,b))
function el(tag,cls='',s=''){let n=document.createElement(tag);n.className=cls;n.textContent=s;return n}
function btn(label,fn,cls=''){let n=el('button',cls,label);n.type='button';n.onclick=fn;return n}
function show(p){
 page=p;['home','edit','queue','stats'].forEach(id=>$(id).hidden=p!==id)
 $$('[data-nav]').forEach(n=>n.classList.toggle('on',n.dataset.nav===(p==='edit'?'home':p)))
 $('heading').textContent={home:'智能脱敏',edit:'脱敏工作台',queue:'处理队列',stats:'处理统计'}[p]
 refresh()
}
function refresh(){
 $('badge').textContent=queue.length
 if(page==='queue')list()
 if(page==='stats')stats()
}
$$('[data-nav]').forEach(b=>b.onclick=()=>show(b.dataset.nav))
$('theme').onclick=()=>document.body.classList.toggle('dark')
$('guide').onclick=()=>$('instructions').showModal()
function choose(s){
 mode=s;$('explain').textContent=scenes[s]
 $('modes').replaceChildren(...Object.keys(scenes).map(k=>btn(k,()=>choose(k),k===s?'on':'')))
}
$('scene').onclick=$('settings').onclick=()=>{
 $('prefs').returnValue='cancel';choose(config.scene);$('words').value=config.words;$('boost').checked=config.boost;$('prefs').showModal()
}
$('prefs').onclose=()=>{if($('prefs').returnValue!=='ok')return
 config={scene:mode,words:$('words').value.split('\n').map(x=>x.trim()).filter(Boolean).slice(0,80).join('\n'),boost:$('boost').checked}
 $('scene').querySelector('span').textContent=mode+'模式';msg('设置已保存，新导入或重新识别时生效')
}
const picked=()=>{ $('files').value='';$('files').click() }
$('add').onclick=picked;$('drop').onclick=picked
$('drop').onkeydown=e=>{if(e.key==='Enter'&&e.target===$('drop'))picked()}
$('files').onchange=e=>add(e.target.files)
document.ondragover=e=>{e.preventDefault();$('drop').classList.add('over')}
document.ondragleave=()=>$('drop').classList.remove('over')
document.ondrop=e=>{e.preventDefault();$('drop').classList.remove('over');add(e.dataTransfer.files)}
document.onpaste=e=>{if(e.clipboardData.files.length&&!document.querySelector('dialog[open]')){e.preventDefault();add(e.clipboardData.files)}}
$('paste').onclick=async e=>{
 e.stopPropagation()
 try{for(const item of await navigator.clipboard.read()){
  const t=item.types.find(v=>v.startsWith('image/'))
  if(t)return add([new File([await item.getType(t)],'剪贴板.png',{type:t})])
 }msg('剪贴板里还没有图片')}catch{msg('请直接按 Ctrl + V 粘贴截图')}
}
$$('[data-sample]').forEach(b=>b.onclick=async()=>{
 const blob=await (await fetch(b.dataset.sample+'.png')).blob()
 add([new File([blob],b.querySelector('span').firstChild.nodeValue+' · 示例.png',{type:'image/png'})])
})
async function add(files){
 const valid=Array.from(files).filter(f=>/image\/(png|jpeg|bmp|webp)$/i.test(f.type)&&f.size<39*1024**2).slice(0,40-queue.length)
 if(valid.length!==files.length)msg('部分文件格式、大小或数量超限，已跳过')
 if(!valid.length)return
 const rows=valid.map(f=>({file:f,url:URL.createObjectURL(f),name:f.name,state:'等待中',cfg:{...config},marks:[],style:'solid',ink:'#20243b',level:22,past:[],next:[]}))
 queue.push(...rows)
 if(rows.length===1)openRow(rows[0]);else show('queue')
 processNext()
}
async function loadImage(row){
 if(row.pic)return row.pic
 const pic=new Image();pic.src=row.url;await pic.decode()
 if(pic.naturalWidth*pic.naturalHeight>24000000||Math.max(pic.naturalWidth,pic.naturalHeight)>16000)throw Error('像素超限，请先裁剪')
 if(queue.includes(row))row.pic=pic
 return pic
}
async function processNext(){
 if(processing)return
 processing=true
 try{
  for(let row;(row=queue.find(r=>r.state==='等待中'));){
   row.state='识别中';refresh()
   try{
    await loadImage(row)
    if(!queue.includes(row))continue
    let form=new FormData();form.append('image',row.file,'image');form.append('words',row.cfg.words);form.append('scene',row.cfg.scene);form.append('boost',row.cfg.boost?'1':'0')
    let res=await api('detect',form),data=await res.json()
    if(!res.ok)throw Error(data.error)
    row.ms=data.ms;row.lines=data.lines;row.marks=[...data.marks.map(m=>({...m,on:true})),...row.marks.filter(m=>m.why==='手动框选')];row.state='已完成'
    row.past=[];row.next=[]
   }catch(e){row.state='失败';row.error=e.message||'识别失败'}
   if(page==='edit'&&row===current)render()
   refresh()
  }
 }finally{processing=false}
}
async function openRow(row){
 current=row;focus=-1;zoom=1;view='mark';setTool('select');show('edit')
 $('filename').textContent=row.name;$('filename').title=row.name;$('busy').hidden=false
 $('boxes').replaceChildren();canvas.width=1;canvas.height=1
 try{await loadImage(row)}catch{show('queue');return}
 if(row!==current||page!=='edit')return
 fit();render()
}
function fit(){
 if(page!=='edit'||!current?.pic)return
 const p=current.pic
 ratio=Math.min((stage.clientWidth-50)/p.width,(stage.clientHeight-50)/p.height,2)*zoom
 paper.style.width=p.width*ratio+'px';paper.style.height=p.height*ratio+'px'
 $('fit').textContent=Math.round(ratio*100)+'%'
}
new ResizeObserver(fit).observe(stage)
function scale(mult){zoom=clamp(zoom*mult,.5,8);fit()}
$('fit').onclick=()=>{zoom=1;fit()};$('in').onclick=()=>scale(1.25);$('out').onclick=()=>scale(.8)
stage.onwheel=e=>{if(e.ctrlKey||!e.shiftKey){e.preventDefault();scale(e.deltaY<0?1.12:1/1.12)}}
$('back').onclick=()=>show('home')
$('rerun').onclick=()=>{
 if(current.marks.some(m=>m.why!=='手动框选')&&!confirm('重新分析将替换自动识别框，保留手动框。继续吗？'))return
 current.cfg={...config};current.state='等待中';focus=-1;view='mark';render();processNext()
}
function paint(row,target,how='masked',part=.5){
 const im=row.pic,w=im.width,h=im.height
 if(target.width!==w)target.width=w;if(target.height!==h)target.height=h
 const c=target.getContext('2d')
 c.clearRect(0,0,w,h);c.drawImage(im,0,0);if(how==='mark')return
 c.save()
 if(how==='split'){c.beginPath();c.rect(w*part,0,w,h);c.clip()}
 for(const {box,on} of row.marks){
  if(!on)continue
  const x=Math.floor(box[0]),y=Math.floor(box[1]),a=Math.ceil(box[2])-x,b=Math.ceil(box[3])-y
  if(a<1||b<1)continue
  if(row.style==='solid'){c.fillStyle=row.ink;c.fillRect(x,y,a,b);continue}
  c.save();c.beginPath();c.rect(x,y,a,b);c.clip()
  if(row.style==='pixel'){
   const aux=el('canvas');aux.width=Math.max(1,Math.floor(a/row.level));aux.height=Math.max(1,Math.floor(b/row.level))
   aux.getContext('2d').drawImage(im,x,y,a,b,0,0,aux.width,aux.height)
   c.imageSmoothingEnabled=false;c.drawImage(aux,x,y,a,b)
  }else{c.fillStyle='#a4aec2';c.fillRect(x,y,a,b);c.filter='blur('+row.level+'px)';c.drawImage(im,0,0)}
  c.restore()
 }
 c.restore()
}
const color=k=>({姓名:'#9152ef',手机号:'#ed7262',人脸:'#ed7262',地址:'#1886ed',二维码:'#0bac8b',邮箱:'#3279f0',学号:'#e18726',手动:'#3377ff'}[k]||'#cb6c14')
function position(n,box){
 const [x,y,X,Y]=box,{width:w,height:h}=current.pic
 Object.assign(n.style,{left:x*100/w+'%',top:y*100/h+'%',width:(X-x)*100/w+'%',height:(Y-y)*100/h+'%'})
}
function overlays(){
 $('boxes').replaceChildren()
 $('boxes').style.cursor=view==='split'?'ew-resize':tool==='draw'?'crosshair':'default'
 $('handle').hidden=view!=='split';$('handle').style.left=split*100+'%'
 if(view!=='mark')return
 current.marks.forEach(({box,kind,on},i)=>{
  const n=el('div','box'+(i===focus?' focus':'')+(on?'':' off'))
  n.dataset.id=i;n.title=kind;n.style.setProperty('--bc',color(kind));n.style.pointerEvents=tool==='draw'?'none':'auto'
  position(n,box);$('boxes').append(n)
 })
}
function render(){
 const r=current;if(!r?.pic)return
 const ready=r.state==='已完成',busy=!ready&&r.state!=='失败'
 $('busy').hidden=!busy
 if(busy){$('busy').querySelector('strong').textContent=r.state==='等待中'?'正在排队…':'正在本机识别…'}
 $('rerun').disabled=busy
 $('summary').textContent=ready?r.cfg.scene+'模式 · '+r.marks.length+' 处候选 · '+(r.ms/1000).toFixed(2)+' 秒':r.error||r.state
 const count=r.marks.filter(m=>m.on).length
 $('nsel').textContent='已选 '+count+' / '+r.marks.length
 $('all').checked=count>0&&count===r.marks.length;$('all').indeterminate=count>0&&count<r.marks.length
 $('results').replaceChildren()
 r.marks.forEach((m,i)=>{
  let li=el('div','result'+(i===focus?' active':'')),ch=el('input'),dot=el('b')
  ch.type='checkbox';ch.checked=m.on;ch.setAttribute('aria-label',m.kind);dot.style.background=color(m.kind)
  ch.onclick=e=>e.stopPropagation();ch.onchange=()=>{snapshot();m.on=ch.checked;render()}
  li.append(ch,dot,el('span','',m.kind),el('small','',m.why))
  li.onclick=()=>{focus=i;view='mark';render();$('boxes').children[i]?.scrollIntoView({block:'nearest',inline:'nearest'})}
  li.onmouseenter=()=>$('boxes').children[i]?.classList.add('focus')
  li.onmouseleave=()=>{if(i!==focus)$('boxes').children[i]?.classList.remove('focus')}
  $('results').append(li)
 })
 if(!r.marks.length&&!busy)$('results').append(el('p','','未标出敏感区域。请仔细检查，按 R 可手动画框。'))
 $$('[data-style]').forEach(b=>b.classList.toggle('on',b.dataset.style===r.style))
 $('ink').hidden=r.style!=='solid';$('ink').value=r.ink;$('level').hidden=r.style==='solid';$('level').value=r.level
 $('tip').textContent=r.style==='solid'?'纯色覆盖，导出前请检查':'仅弱化外观，隐私请用纯色'
 $('undo').disabled=!r.past.length;$('redo').disabled=!r.next.length;$('remove').disabled=focus<0||!r.marks[focus]
 $('view').classList.toggle('on',view==='masked');$('compare').classList.toggle('on',view==='split')
 $('view').lastChild.textContent=view==='mark'?'预览效果':'返回编辑'
 ;['copy','save','view','compare','draw','select'].forEach(k=>$(k).disabled=busy)
 paint(r,canvas,view,split);overlays()
}
function snapshot(){
 current.past.push(structuredClone(current.marks));if(current.past.length>60)current.past.shift();current.next=[]
}
function historyMove(a,b){
 if(!current[a].length)return
 current[b].push(current.marks);current.marks=current[a].pop();focus=-1;view='mark';render()
}
$('undo').onclick=()=>historyMove('past','next');$('redo').onclick=()=>historyMove('next','past')
$('remove').onclick=()=>{if(focus<0)return;snapshot();current.marks.splice(focus,1);focus=-1;render()}
$('all').onchange=()=>{snapshot();current.marks.forEach(m=>m.on=$('all').checked);render()}
$$('[data-style]').forEach(b=>b.onclick=()=>{current.style=b.dataset.style;view='masked';render()})
$('ink').oninput=()=>{current.ink=$('ink').value;view='masked';render()}
$('level').oninput=()=>{current.level=+$('level').value;view='masked';render()}
$('compare').onclick=()=>{view=view==='split'?'mark':'split';split=.5;render()}
$('view').onclick=()=>{view=view==='mark'?'masked':'mark';render()}
function setTool(t){tool=t;['select','draw'].forEach(k=>$(k).classList.toggle('on',t===k))}
for(const k of ['select','draw'])$(k).onclick=()=>{setTool(k);view='mark';render()}
function point(e){
 const rect=paper.getBoundingClientRect()
 return [clamp(Math.round((e.clientX-rect.left)/ratio),0,current.pic.width),clamp(Math.round((e.clientY-rect.top)/ratio),0,current.pic.height)]
}
$('boxes').onpointerdown=e=>{
 if(e.button!==0)return
 $('boxes').setPointerCapture(e.pointerId)
 if(space){drag={pan:true,x:e.clientX,y:e.clientY,left:stage.scrollLeft,top:stage.scrollTop};return}
 const [x,y]=point(e)
 if(view==='split'){drag={compare:true};move(e);return}
 if(view!=='mark')return
 if(tool==='draw'){
  snapshot();focus=current.marks.length;current.marks.push({box:[x,y,x,y],kind:'手动',why:'手动框选',on:true});drag={x,y,draw:true}
 }else{
  focus=e.target.dataset.id===undefined?-1:+e.target.dataset.id
  if(focus>=0){
   const b=current.marks[focus].box.slice()
   drag={x,y,b,resize:Math.abs(x-b[2])*ratio<13&&Math.abs(y-b[3])*ratio<13}
  }
 }
 overlays()
}
function move(e){
 if(!drag)return
 if(drag.pan){stage.scrollTo(drag.left+drag.x-e.clientX,drag.top+drag.y-e.clientY);return}
 const [x,y]=point(e)
 if(drag.compare){split=x/current.pic.width;paint(current,canvas,view,split);$('handle').style.left=split*100+'%';return}
 if(!drag.changed&&!drag.draw)snapshot()
 drag.changed=true
 const {b}=drag,item=current.marks[focus]
 if(drag.draw)item.box=[Math.min(x,drag.x),Math.min(y,drag.y),Math.max(x,drag.x),Math.max(y,drag.y)]
 else if(drag.resize)item.box=[b[0],b[1],Math.max(b[0]+3,x),Math.max(b[1]+3,y)]
 else{
  const dx=clamp(x-drag.x,-b[0],current.pic.width-b[2]),dy=clamp(y-drag.y,-b[1],current.pic.height-b[3])
  item.box=[b[0]+dx,b[1]+dy,b[2]+dx,b[3]+dy]
 }
 position($('boxes').children[focus],item.box)
}
$('boxes').onpointermove=move
$('boxes').onpointerup=$('boxes').onpointercancel=()=>{
 if(drag?.draw){
  const [x,y,X,Y]=current.marks[focus].box
  if(X-x<3||Y-y<3){current.marks.pop();current.past.pop();focus=-1}
  setTool('select')
 }
 drag=null;render()
}

async function output(row){
 await loadImage(row)
 const c=el('canvas');paint(row,c)
 return new Promise((resolve,reject)=>c.toBlob(blob=>blob?resolve(blob):reject(Error('导出失败')),'image/png'))
}
function download(blob,name){
 const a=el('a');a.href=URL.createObjectURL(blob);a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),30000)
}
async function exportRow(copy){
 const row=current
 if(!row.marks.some(m=>m.on)&&!confirm('还未选择遮挡区域，将导出未遮挡的图片，确定继续吗？'))return
 try{
  const blob=await output(row)
  if(copy){await navigator.clipboard.write([new ClipboardItem({'image/png':blob})]);msg('已复制处理结果')}
  else{download(blob,row.name.replace(/\.[^.]+$/,'')+'-已处理.png');msg('已生成 PNG，请在下载位置查看')}
 }catch{msg(copy?'复制失败，可使用导出图片':'导出失败，请重新尝试')}
}
$('save').onclick=()=>exportRow(false);$('copy').onclick=()=>exportRow(true)
function discard(row){
 queue=queue.filter(q=>q!==row);URL.revokeObjectURL(row.url)
 if(current===row){current=null;canvas.width=1;canvas.height=1;$('boxes').replaceChildren();$('results').replaceChildren();$('filename').textContent=''}
}
$('clear').onclick=()=>{
 if(queue.length&&confirm('从本次队列中移除全部图片？未导出的编辑会丢失，原文件不受影响。')){for(const r of queue)discard(r);refresh()}
}
function list(){
 const n=queue.filter(r=>r.state==='已完成').length
 $('qinfo').textContent=queue.length?'已完成 '+n+' / '+queue.length+' 张 · 请逐张检查后再导出':'添加多张图片，自动排队识别。'
 $('zip').disabled=!n||n!==queue.length||zipping
 $('clear').disabled=!queue.length||zipping
 $('list').replaceChildren(...queue.map(r=>{
  const li=el('div','qrow'),img=el('img'),info=el('div')
  img.src=r.url;info.append(el('strong','',r.name),el('small','',r.cfg.scene+' · '+r.state+'  '+(r.error|| (r.state==='已完成'?'已选 '+r.marks.filter(m=>m.on).length+' 处':''))))
  const del=btn('移除',()=>{if(confirm('移除此任务和它的编辑记录？')){discard(r);refresh()}});del.disabled=zipping
  li.append(img,info,btn('查看',()=>openRow(r),'outline'),del);return li
 }))
}
let zipping=false
$('zip').onclick=async()=>{
 const rows=queue.slice(),empty=rows.filter(r=>!r.marks.some(m=>m.on)).length
 if(!confirm('将按每张图的当前设置导出 '+rows.length+' 张，其中 '+empty+' 张没有任何遮挡。已逐张确认？'))return
 zipping=true;list()
 try{
  let f=new FormData(),total=0
  for(const r of rows){
   const b=await output(r);total+=b.size
   if(total>39*1024**2)throw Error('处理后总大小超过 39 MB，请分批导出')
   f.append('images',b,'redacted.png')
  }
  const res=await api('zip',f);if(!res.ok)throw Error('打包失败，请分批导出')
  download(await res.blob(),'隐迹-批量处理.zip');msg('已生成压缩包')
 }catch(e){msg(e.message)}finally{zipping=false;list()}
}
function stats(){
 let done=queue.filter(r=>r.state==='已完成'),groups={},n=0,time=0
 done.forEach(r=>{time+=r.ms;r.marks.filter(m=>m.on).forEach(m=>{n++;groups[m.kind]=(groups[m.kind]||0)+1})})
 $('metrics').replaceChildren(...[['完成识别',done.length+' 张'],['已选区域',n+' 处'],['平均推理',done.length?(time/done.length/1000).toFixed(2)+' 秒':'—']].map(([k,v])=>{let d=el('div');d.append(el('small','',k),el('b','',v));return d}))
 $('counts').replaceChildren(el('h3','','已选区域分布'))
 if(!n)$('counts').append(el('p','','导入图片并选择遮挡区域后，将在这里显示分类统计。'))
 Object.entries(groups).sort((a,b)=>b[1]-a[1]).forEach(([k,v])=>{let li=el('div','line'),bar=el('span'),b=el('b');b.style.width=v/n*100+'%';bar.append(b);li.append(el('strong','',k),bar,el('small','',String(v)));$('counts').append(li)})
}
document.onkeydown=e=>{
 if(document.querySelector('dialog[open]')||drag)return
 const k=e.key.toLowerCase()
 if(e.ctrlKey&&k==='o'){e.preventDefault();picked();return}
 if(page!=='edit'||!current?.pic||!$('busy').hidden)return
 if(e.code==='Space'&&e.target.tagName!=='BUTTON'){space=true;e.preventDefault();return}
 const a=e.ctrlKey?({s:'save',z:'undo',y:'redo'}[k]):({delete:'remove',v:'select',r:'draw',escape:'select'}[k])
 if(a){e.preventDefault();$(a).click()}
}
document.onkeyup=e=>{if(e.code==='Space')space=false}
window.onblur=()=>space=false
show('home')
