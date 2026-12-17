#!/usr/bin/env python3
"""An origin that trusts X-User, behind a proxy that either overwrites it or
passes it through. Two clients: one sends the header, one does not.

  python3 header_probe.py
"""
import http.server
import threading
import urllib.request

MODE = {'proxy': 'pass-through'}
WHOAMI = {}


class Origin(http.server.BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def log_message(self, *a):
        pass

    def do_GET(self):
        user = self.headers.get('X-User', 'anonymous')
        body = ('served as %s' % user).encode()
        self.send_response(200)
        self.send_header('content-length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)


class Proxy(http.server.BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def log_message(self, *a):
        pass

    def do_GET(self):
        incoming = self.headers.get('X-User')
        if MODE['proxy'] == 'overwrite':
            out = {'X-User': 'authenticated-alice'}
        else:
            out = {'X-User': incoming} if incoming else {}
        req = urllib.request.Request('http://127.0.0.1:8797/me', headers=out)
        with urllib.request.urlopen(req, timeout=10) as r:
            body = r.read()
        self.send_response(200)
        self.send_header('content-length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def ask(send_header):
    headers = {'X-User': 'attacker-bob'} if send_header else {}
    req = urllib.request.Request('http://127.0.0.1:8798/me', headers=headers)
    with urllib.request.urlopen(req, timeout=10) as r:
        return r.read().decode()


def main():
    for port, h in ((8797, Origin), (8798, Proxy)):
        srv = http.server.ThreadingHTTPServer(('127.0.0.1', port), h)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
    print('%-14s %-14s %s' % ('proxy mode', 'client sends', 'origin saw'))
    for mode in ('pass-through', 'overwrite'):
        MODE['proxy'] = mode
        for sends in (False, True):
            print('%-14s %-14s %s' % (mode, 'X-User: attacker' if sends else 'nothing', ask(sends)))


if __name__ == '__main__':
    main()
