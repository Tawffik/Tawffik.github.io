#!/usr/bin/env python3
"""A loopback target with one planted timing flaw and one planted race, plus
their fixed twins. Every flaw here is intentional and local: the point is to
give a rig something that must come back PROVEN on one build and NOT-PROVEN on
the other, so the rig's verdict is testable without a live target.

  python3 target.py            # vulnerable build on :8731
  python3 target.py --safe     # fixed build on :8731
"""
import argparse
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

STATE = {'balance': 100, 'redeemed': 0}
LOCK = threading.Lock()


class Handler(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    safe = False

    def log_message(self, *a):
        pass

    def _send(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header('content-type', 'application/json')
        self.send_header('content-length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        u = urlparse(self.path)
        q = parse_qs(u.query)
        if u.path == '/fast':
            return self._send(200, {'ok': True})
        if u.path == '/slow':
            ms = float(q.get('ms', ['0'])[0])
            time.sleep(ms / 1000.0)
            return self._send(200, {'ok': True})
        if u.path == '/coupon/reset':
            STATE['balance'] = 100
            STATE['redeemed'] = 0
            return self._send(200, {'ok': True})
        if u.path == '/coupon/state':
            return self._send(200, dict(STATE))
        if u.path == '/coupon/redeem':
            # vulnerable build: check then act with no lock, so concurrent
            # requests all see the coupon unused and all redeem it.
            if self.safe:
                with LOCK:
                    if STATE['redeemed'] >= 1:
                        return self._send(409, {'ok': False, 'reason': 'already redeemed'})
                    STATE['redeemed'] += 1
                    STATE['balance'] -= 100
                    return self._send(200, {'ok': True})
            if STATE['redeemed'] >= 1:
                return self._send(409, {'ok': False, 'reason': 'already redeemed'})
            time.sleep(0.05)          # the window the race lives in
            STATE['redeemed'] += 1
            STATE['balance'] -= 100
            return self._send(200, {'ok': True})
        return self._send(404, {'ok': False, 'reason': 'no route'})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--port', type=int, default=8731)
    ap.add_argument('--safe', action='store_true')
    a = ap.parse_args()
    Handler.safe = a.safe
    srv = ThreadingHTTPServer(('127.0.0.1', a.port), Handler)
    print('listening on 127.0.0.1:%d build=%s' % (a.port, 'safe' if a.safe else 'vulnerable'), flush=True)
    srv.serve_forever()


if __name__ == '__main__':
    main()
