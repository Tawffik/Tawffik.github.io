#!/usr/bin/env python3
"""Which CORS configurations a browser will actually honour with credentials?

Three server configurations, one foreign origin, one same-site origin. The
verdict is computed from the Fetch rules, not guessed: a browser exposes a
credentialed response only when Access-Control-Allow-Origin is the exact
request origin (never `*`) and Access-Control-Allow-Credentials is true.

  python3 cors_probe.py
"""
import http.server
import threading
import urllib.request

SITE = 'https://app.example'
FOREIGN = 'https://evil.example'
CONFIG = {'mode': 'reflect-credentials'}


def headers_for(mode, origin):
    if mode == 'reflect-credentials':
        return {'Access-Control-Allow-Origin': origin,
                'Access-Control-Allow-Credentials': 'true',
                'Access-Control-Allow-Methods': 'GET, POST'}
    if mode == 'allowlist':
        allowed = origin in (SITE,)
        return {'Access-Control-Allow-Origin': origin if allowed else '',
                'Access-Control-Allow-Methods': 'GET, POST'}
    if mode == 'wildcard-credentials':
        return {'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Credentials': 'true',
                'Access-Control-Allow-Methods': 'GET, POST'}
    return {}


def browser_exposes(headers, origin, credentialed):
    """The rule a browser applies before it lets script read the response."""
    allow_origin = headers.get('Access-Control-Allow-Origin', '')
    allow_creds = headers.get('Access-Control-Allow-Credentials', '') == 'true'
    if not allow_origin:
        return False, 'no allow-origin'
    if allow_origin == '*':
        if credentialed:
            return False, 'wildcard with credentials is rejected'
        return True, 'wildcard, no credentials'
    if allow_origin != origin:
        return False, 'allow-origin does not match the request origin'
    if credentialed and not allow_creds:
        return False, 'credentials not allowed'
    return True, 'exact origin' + (', credentials allowed' if allow_creds else '')


class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def log_message(self, *a):
        pass

    def _respond(self, body=b'ok'):
        origin = self.headers.get('Origin', '')
        for k, v in headers_for(CONFIG['mode'], origin).items():
            if v:
                self.send_header(k, v)
        self.send_header('content-length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        self._respond(b'')

    def do_GET(self):
        self.send_response(200)
        self._respond()


def probe(mode, origin, credentialed):
    CONFIG['mode'] = mode
    req = urllib.request.Request('http://127.0.0.1:8793/data', headers={'Origin': origin})
    with urllib.request.urlopen(req, timeout=10) as r:
        hdrs = {k: v for k, v in r.headers.items() if k.lower().startswith('access-control')}
    ok, why = browser_exposes(hdrs, origin, credentialed)
    return ok, why, hdrs


def main():
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8793), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    print('%-22s %-18s %-14s %s' % ('config', 'origin', 'browser', 'why'))
    for mode in ('reflect-credentials', 'allowlist', 'wildcard-credentials'):
        for origin, label in ((SITE, 'same-site'), (FOREIGN, 'foreign')):
            ok, why, hdrs = probe(mode, origin, True)
            print('%-22s %-18s %-14s %s' % (mode, label, 'EXPOSES' if ok else 'blocks', why))


if __name__ == '__main__':
    main()
