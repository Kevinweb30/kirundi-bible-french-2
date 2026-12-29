import http.server,os,re,sys
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
    def send_head(s):
        p=s.translate_path(s.path); r=re.match(r'bytes=(\d+)-(\d*)',s.headers.get('Range','') or '')
        if not r or not os.path.isfile(p): return super().send_head()
        n=os.path.getsize(p); i=int(r[1]); j=min(int(r[2]) if r[2] else n-1,n-1); f=open(p,'rb'); f.seek(i); import io; b=f.read(j-i+1)
        s.send_response(206); s.send_header('Content-Type',s.guess_type(p)); s.send_header('Content-Range',f'bytes {i}-{j}/{n}'); s.send_header('Content-Length',str(len(b))); s.send_header('Accept-Ranges','bytes'); s.end_headers(); return io.BytesIO(b)
os.chdir(sys.argv[1]); http.server.ThreadingHTTPServer(('127.0.0.1',8130),H).serve_forever()
