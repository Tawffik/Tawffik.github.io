#!/usr/bin/env python3
"""A proxy that strips an internal header on the way in and, depending on its
mode, does or does not strip internal headers on the way out.

  python3 header_echo.py
"""
import http.server
import threading
import urllib.request

MODE = {'outbound': 'pass-through'}
INTERNAL = ('X-Internal-User', 'X-Debug-Sql', 'X-Cache-Key')


class Origin(http.server.BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def log_message(self, *a):
        pass

    def do_GET(self):
        body = b'ok'
        self.send_response(200)
        self.send_header('content-length', str(len(body)))
        self.send_header('X-Internal-User', 'alice@corp')
        self.send_header('X-Debug-Sql', 'SELECT * FROM invoices WHERE user=1')
        self.send_header('X-Cache-Key', 'invoices:user:1')
        self.end_headers()
        self.wfile.write(body)


class Proxy(http.server.BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def log_message(self, *a):
        pass

    def do_GET(self):
        # inbound: always drop the client's attempt to set internal headers
        fwd = {'X-Internal-User': 'gateway'}
        with urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8801/x', headers=fwd),
                                    timeout=10) as r:
            body = r.read()
            out = list(r.headers.items())
        self.send_response(200)
        self.send_header('content-length', str(len(body)))
        for k, v in out:
            if MODE['outbound'] == 'strip' and k in INTERNAL:
                continue
            if k.lower() in ('content-length', 'transfer-encoding'):
                continue
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)


def client_sees():
    req = urllib.request.Request('http://127.0.0.1:8802/x', headers={'X-Internal-User': 'attacker'})
    with urllib.request.urlopen(req, timeout=10) as r:
        return {k: v for k, v in r.headers.items() if k in INTERNAL}


def main():
    for port, h in ((8801, Origin), (8802, Proxy)):
        srv = http.server.ThreadingHTTPServer(('127.0.0.1', port), h)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
    for mode in ('pass-through', 'strip'):
        MODE['outbound'] = mode
        seen = client_sees()
        print('%-12s client sees %d of %d internal headers: %s'
              % (mode, len(seen), len(INTERNAL), ', '.join(sorted(seen)) or '-'))


if __name__ == '__main__':
    main()
