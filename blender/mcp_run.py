"""mcp-for-blender eklentisinin soketine (localhost:9876) betik gönderir.
Kullanım: python3 mcp_run.py betik.py [k=v ...]"""
import json, socket, sys, os
path = os.path.abspath(sys.argv[1]); args = dict(a.split('=', 1) for a in sys.argv[2:])
code = f"import sys\nARGS={args!r}\n__file__={path!r}\nexec(compile(open({path!r}).read(), {path!r}, 'exec'), globals())"
s = socket.create_connection(('localhost', 9876)); s.settimeout(1800)
s.sendall(json.dumps({'type': 'execute_code', 'params': {'code': code}}).encode())
buf = b''
while True:
    d = s.recv(65536)
    if not d: break
    buf += d
    try: r = json.loads(buf); break
    except ValueError: pass
if r['status'] != 'success':
    try: print(json.loads(r['message'])['traceback'])
    except Exception: print(r['message'])
    sys.exit(1)
print(r['result']['result'])
