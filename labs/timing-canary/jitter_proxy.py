#!/usr/bin/env python3
"""A forwarding proxy that adds random latency, so a timing rig can be calibrated
on a path that looks like a network instead of a loopback.

  python3 jitter_proxy.py --listen 8741 --upstream 8731 --jitter-ms 80

Every request gets a uniform random delay between 0 and --jitter-ms before it is
forwarded. With --jitter-ms 0 it is a pass-through control: if the rig's verdicts
differ between the control and the jittered path, the difference is the path.

Standard library only, loopback only.
"""
import argparse
import random
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

UPSTREAM = 'http://127.0.0.1:8731'
JITTER_MS = 0.0
RNG = random.Random(11)


class Proxy(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def log_message(self, *a):
        pass

    def do_GET(self):
        if JITTER_MS:
            time.sleep(RNG.uniform(0, JITTER_MS) / 1000.0)
        try:
            with urllib.request.urlopen(UPSTREAM + self.path, timeout=20) as r:
                body = r.read()
                code = r.status
        except Exception as e:
            body = str(e).encode()
            code = 502
        self.send_response(code)
        self.send_header('content-type', 'application/json')
        self.send_header('content-length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main():
    global UPSTREAM, JITTER_MS
    ap = argparse.ArgumentParser()
    ap.add_argument('--listen', type=int, default=8741)
    ap.add_argument('--upstream', type=int, default=8731)
    ap.add_argument('--jitter-ms', type=float, default=0.0)
    a = ap.parse_args()
    UPSTREAM = 'http://127.0.0.1:%d' % a.upstream
    JITTER_MS = a.jitter_ms
    srv = ThreadingHTTPServer(('127.0.0.1', a.listen), Proxy)
    print('proxy on %d -> %d jitter=%sms' % (a.listen, a.upstream, a.jitter_ms), flush=True)
    srv.serve_forever()


if __name__ == '__main__':
    main()
