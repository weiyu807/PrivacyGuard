"""Localhost-only desktop host. Random per-launch key, no user-supplied paths."""
import json,os,secrets,sys,threading,time,subprocess,webbrowser,io
from pathlib import Path
from flask import Flask,request,abort,send_from_directory,Response,Request
from waitress import create_server

base=Path(__file__).resolve().parent
web=base/'web'
app=Flask(__name__,static_folder=None)
class MemoryRequest(Request):
 def _get_file_stream(self,*args,**kwargs):
  return io.BytesIO()
app.request_class=MemoryRequest
app.config['MAX_CONTENT_LENGTH']=40*1024**2
key=secrets.token_urlsafe(32)
ready=threading.Event()
engine=None
err=''
last=time.monotonic()
host=''

def prepare():
 global engine,err
 try:
  from engine import Engine
  engine=Engine()
 except Exception as exc:
  err=type(exc).__name__+': '+str(exc)[-400:]
 finally:ready.set()

@app.before_request
def protect():
 global last
 if request.host!=host or request.headers.get('Sec-Fetch-Site')=='cross-site':abort(403)
 if request.path.startswith('/api/'):
  if not secrets.compare_digest(request.headers.get('X-Session',''),key):abort(403)
  last=time.monotonic()
@app.after_request
def headers(response):
 response.headers.update({'Cache-Control':'no-store','Referrer-Policy':'no-referrer',
   'X-Frame-Options':'DENY','X-Content-Type-Options':'nosniff',
   'Content-Security-Policy':"default-src 'self'; img-src 'self' data: blob:; style-src 'self' 'unsafe-inline'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'"})
 return response
@app.get('/')
def home():return send_from_directory(web,'index.html')
@app.get('/<name>')
def asset(name):return send_from_directory(web,name)
@app.get('/api/status')
def status():return {'state':'error' if err else 'ready' if ready.is_set() else 'loading','error':err}
@app.post('/api/detect')
def detect():
 if not ready.wait(90) or engine is None:return {'error':err or '引擎加载超时'},503
 import cv2,numpy as np
 from PIL import Image,ImageOps
 try:
  file=request.files['image']
  # Multipart data uses Flask defaults. The UI passes only a PNG with normalized orientation.
  with Image.open(file.stream,formats=['PNG','JPEG','WEBP','BMP']) as im:
   if im.width*im.height>24000000 or max(im.size)>16000:raise ValueError()
   rgb=ImageOps.exif_transpose(im).convert('RGB')
   img=cv2.cvtColor(np.asarray(rgb),cv2.COLOR_RGB2BGR)
  words=request.form.get('words','')[:2000].splitlines()[:80]
  return engine.run(img,request.form.get('scene','通用'),words,request.form.get('boost')=='1')
 except Exception as ex:
  return {'error':'图片读取或分析失败，请尝试其他图片。('+type(ex).__name__+')'},422
@app.post('/api/zip')
def package():
 import zipfile
 buffer=io.BytesIO()
 with zipfile.ZipFile(buffer,'w') as z:
  for i,file in enumerate(request.files.getlist('images')):
   data=file.read()
   if not data.startswith(b'\x89PNG\r\n\x1a\n'):abort(400)
   z.writestr(f'protected-{i+1:03}.png',data)
 return Response(buffer.getvalue(),mimetype='application/zip')

def main():
 global host
 server=create_server(app,host='127.0.0.1',port=0,threads=4,max_request_body_size=41*1024**2,
                      inbuf_overflow=42*1024**2)
 host='127.0.0.1:'+str(server.effective_port)
 url='http://'+host+'/#'+key
 threading.Thread(target=prepare,daemon=True).start()
 if '--test' in sys.argv:
  if sys.stdout:print(url,flush=True)
  Path('session.test').write_text(url)
 else:
  exe=next((p for p in (Path(os.environ.get(env,''))/'Microsoft/Edge/Application/msedge.exe' for env in ['ProgramFiles(x86)','ProgramFiles','LOCALAPPDATA']) if p.is_file()),None)
  if exe:
   subprocess.Popen([str(exe),'--app='+url,'--window-size=1360,900','--no-first-run'])
  else:webbrowser.open(url)
 def check():
  while time.monotonic()-last<180:time.sleep(10)
  os._exit(0)
 if '--test' not in sys.argv:threading.Thread(target=check,daemon=True).start()
 server.run()
if __name__=='__main__':main()
