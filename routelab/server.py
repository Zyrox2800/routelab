"""Local-only web interface; no third-party services or dependencies."""
import argparse
import json
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from .search import ALGORITHMS, search

STATIC = Path(__file__).parent / 'static'
FILES = {'/': ('index.html','text/html'), '/app.js': ('app.js','text/javascript'), '/style.css': ('style.css','text/css')}

class Handler(BaseHTTPRequestHandler):
    def send(self, status, body, mime):
        self.send_response(status)
        self.send_header('Content-Type', mime+'; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Security-Policy', "default-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'")
        self.end_headers()
        self.wfile.write(body)
    def reply(self,status,data):
        self.send(status,json.dumps(data,allow_nan=False).encode(),'application/json')
    def do_GET(self):
        if self.path not in FILES:
            return self.reply(404,{'error':'Not found'})
        path,mime=FILES[self.path]
        self.send(200,(STATIC/path).read_bytes(),mime)
    def do_POST(self):
        if self.path != '/api/search':
            return self.reply(404,{'error':'Not found'})
        try:
            if self.headers.get_content_type() != 'application/json':
                raise ValueError('Expected application/json.')
            length = int(self.headers.get('Content-Length','0'))
            if not 0 < length <= 65536:
                raise ValueError('Invalid request size.')
            data=json.loads(self.rfile.read(length))
            if not isinstance(data,dict): raise ValueError('Expected an object.')
            algorithms=data.get('algorithms',list(ALGORITHMS))
            if not isinstance(algorithms,list) or not 1<=len(algorithms)<=3 or any(a not in ALGORITHMS for a in algorithms):
                raise ValueError('Invalid algorithms.')
            results={a:asdict(search(data['grid'],data['start'],data['goal'],a)) for a in algorithms}
            self.reply(200,results)
        except (ValueError,KeyError,TypeError,OverflowError) as exc:
            self.reply(400,{'error':str(exc)})


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int,default=8000)
    args=parser.parse_args()
    with ThreadingHTTPServer(('127.0.0.1',args.port),Handler) as server:
        print(f'RouteLab: http://127.0.0.1:{server.server_port}',flush=True)
        try: server.serve_forever()
        except KeyboardInterrupt: pass

if __name__=='__main__': main()
