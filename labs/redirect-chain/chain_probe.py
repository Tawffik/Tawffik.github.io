#!/usr/bin/env python3
"""A redirect check that validates the first hop, and a client that follows all
of them.

Two loopback origins on different ports. Origin A is the allowed one, origin B
is not. The check looks at the Location of the first response only; the client
follows the whole chain.

  python3 chain_probe.py
"""
import http.server
import threading
import urllib.error
import urllib.request

A, B = 8794, 8795
CANARY = 'protected-body-canary'
CHAINS = {
    '/one-allowed': ('/hop', 'A'),          # single hop to A
    '/one-denied': ('/hop-b', 'B'),         # single hop to B
    '/three-tail-denied': ('/mid', 'A'),    # A -> A -> B
}


class OriginA(http.server.BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def log_message(self, *a):
        pass

    def do_GET(self):
        path = self.path
        if path == '/one-allowed':
            self.send_response(302)
            self.send_header('location', 'http://127.0.0.1:%d/hop' % A)
            self.send_header('content-length', '0')
            self.end_headers()
        elif path == '/one-denied':
            self.send_response(302)
            self.send_header('location', 'http://127.0.0.1:%d/hop-b' % B)
            self.send_header('content-length', '0')
            self.end_headers()
        elif path == '/three-tail-denied':
            self.send_response(302)
            self.send_header('location', 'http://127.0.0.1:%d/mid' % A)
            self.send_header('content-length', '0')
            self.end_headers()
        elif path == '/mid':
            self.send_response(302)
            self.send_header('location', 'http://127.0.0.1:%d/hop-b' % B)
            self.send_header('content-length', '0')
            self.end_headers()
        elif path == '/hop':
            body = b'public-body'
            self.send_response(200)
            self.send_header('content-length', str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(404)
            self.send_header('content-length', '0')
            self.end_headers()


class OriginB(http.server.BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def log_message(self, *a):
        pass

    def do_GET(self):
        body = CANARY.encode()
        self.send_response(200)
        self.send_header('content-length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def first_location(path):
    op = urllib.request.build_opener(NoRedirect)
    try:
        op.open('http://127.0.0.1:%d%s' % (A, path), timeout=10)
        return None
    except urllib.error.HTTPError as e:
        return e.headers.get('location')


def check_passes(path):
    """The check as it is usually written: look at the first Location."""
    loc = first_location(path)
    if not loc:
        return True, 'no redirect'
    allowed = ('127.0.0.1:%d' % A) in loc
    return allowed, loc


def client_lands(path):
    with urllib.request.urlopen('http://127.0.0.1:%d%s' % (A, path), timeout=10) as r:
        return r.read().decode()


def main():
    for port, h in ((A, OriginA), (B, OriginB)):
        srv = http.server.ThreadingHTTPServer(('127.0.0.1', port), h)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
    print('%-22s %-10s %-28s %s' % ('chain', 'check', 'first hop', 'client landed'))
    for path in CHAINS:
        ok, loc = check_passes(path)
        landed = client_lands(path)
        where = 'DISALLOWED origin' if CANARY in landed else 'allowed origin'
        print('%-22s %-10s %-28s %s' % (path, 'PASS' if ok else 'FAIL', loc or '-', where))


if __name__ == '__main__':
    main()
