import json, secrets, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
TOKEN=secrets.token_urlsafe(32)
PORT=8766
class Handler(BaseHTTPRequestHandler):
    def reply(self, data, status=200, kind='application/json'):
        body=data.encode() if isinstance(data,str) else json.dumps(data).encode()
        self.send_response(status); self.send_header('Content-Type',kind+'; charset=utf-8'); self.send_header('Content-Length',str(len(body))); self.send_header('Cache-Control','no-store'); self.send_header('X-Content-Type-Options','nosniff'); self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        if self.headers.get('Host') != f'127.0.0.1:{PORT}': return self.reply({'error':'Invalid host'},403)
        if self.path=='/': return self.reply(Path(__file__).with_name('index.html').read_text().replace('__TOKEN__',TOKEN),kind='text/html')
        self.reply({'error':'Not found'},404)
    def do_POST(self):
        if self.path!='/chat' or self.headers.get('Host')!=f'127.0.0.1:{PORT}' or self.headers.get('X-WE-Token')!=TOKEN or self.headers.get('Origin')!=f'http://127.0.0.1:{PORT}': return self.reply({'error':'Forbidden'},403)
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=16000: raise ValueError()
            d=json.loads(self.rfile.read(n)); prompt=d['prompt']; model=d['model']; lang=d['lang']
            if not isinstance(prompt,str) or not 0<len(prompt)<=4000 or not isinstance(model,str) or not 0<len(model)<=100 or lang not in ('de','en'): raise ValueError()
        except (ValueError,KeyError,TypeError): return self.reply({'error':'Invalid input'},400)
        payload={'model':model,'stream':False,'messages':[{'role':'system','content':'You are WE AI, a voluntary assistant. Respect autonomy and privacy. Be factual, acknowledge uncertainty, encourage constructive dialogue. Reply in '+('German' if lang=='de' else 'English')},{'role':'user','content':prompt}]}
        try:
            req=urllib.request.Request('http://127.0.0.1:11434/api/chat',data=json.dumps(payload).encode(),headers={'Content-Type':'application/json'})
            with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req,timeout=120) as r: answer=json.loads(r.read(2000000))['message']['content']
            self.reply({'answer':answer})
        except Exception: self.reply({'error':'Local Ollama/model unavailable. Check installation and model name.'},503)
if __name__=='__main__':
    print(f'WE AI: http://127.0.0.1:{PORT}'); ThreadingHTTPServer(('127.0.0.1',PORT),Handler).serve_forever()
