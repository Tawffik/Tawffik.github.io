#!/usr/bin/env python3
"""Does a shared cache hand one user another user's response?

A tiny origin with three header configurations, a tiny shared cache in front of
it, and two users. The cache is deliberately simple: keyed by path, honours
Cache-Control: no-store and private, ignores Vary. That simplification is the
thing a real cache is careful about, and it is stated here rather than hidden.

  python3 cache_probe.py
"""
import http.server
import threading
import urllib.request

PROFILES = {'alice': 'alice-note-canary', 'bob': 'bob-note-canary'}
CONFIG = {'mode': 'public'}
CACHE = {}
STATS = {'hit': 0, 'miss': 0}


class Origin(http.server.BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def log_message(self, *a):
        pass

    def do_GET(self):
        if self.path != '/me':
            self.send_response(404)
            self.send_header('content-length', '0')
            self.end_headers()
            return
        user = self.headers.get('X-User', '')
        if user not in PROFILES:
            self.send_response(404)
            self.send_header('content-length', '0')
            self.end_headers()
            return
        body = ('profile of %s: %s' % (user, PROFILES[user])).encode()
        self.send_response(200)
        self.send_header('content-type', 'text/plain')
        self.send_header('content-length', str(len(body)))
        mode = CONFIG['mode']
        if mode == 'public':
            self.send_header('cache-control', 'public, max-age=60')
        elif mode == 'private':
            self.send_header('cache-control', 'private, max-age=60')
        elif mode == 'nostore':
            self.send_header('cache-control', 'no-store')
        self.end_headers()
        self.wfile.write(body)


class Cache(http.server.BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def log_message(self, *a):
        pass

    def do_GET(self):
        key = self.path
        if key in CACHE:
            STATS['hit'] += 1
            body, cc = CACHE[key]
        else:
            STATS['miss'] += 1
            req = urllib.request.Request('http://127.0.0.1:8791' + self.path,
                                         headers={'X-User': self.headers.get('X-User', '')})
            with urllib.request.urlopen(req, timeout=10) as r:
                body, cc = r.read(), r.headers.get('cache-control', '')
            storable = 'no-store' not in cc and 'private' not in cc
            if storable:
                CACHE[key] = (body, cc)
        self.send_response(200)
        self.send_header('content-type', 'text/plain')
        self.send_header('content-length', str(len(body)))
        self.send_header('x-cache', 'HIT' if STATS['hit'] and body in [v[0] for v in CACHE.values()] and key in CACHE else 'MISS')
        self.end_headers()
        self.wfile.write(body)


def fetch(url, user):
    req = urllib.request.Request(url, headers={'X-User': user})
    with urllib.request.urlopen(req, timeout=10) as r:
        return r.read().decode()


def run(mode):
    CONFIG['mode'] = mode
    CACHE.clear()
    STATS.update({'hit': 0, 'miss': 0})
    base = 'http://127.0.0.1:8792'
    a = fetch(base + '/me', 'alice')
    b = fetch(base + '/me', 'bob')
    leaked = PROFILES['alice'] in b
    return {'mode': mode, 'alice_body': a, 'bob_body': b, 'bob_saw_alice': leaked}


def main():
    for port, handler in ((8791, Origin), (8792, Cache)):
        srv = http.server.ThreadingHTTPServer(('127.0.0.1', port), handler)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
    print('%-8s %-6s %s' % ('mode', 'leak', 'bob got'))
    for mode in ('public', 'private', 'nostore'):
        r = run(mode)
        print('%-8s %-6s %s' % (mode, 'YES' if r['bob_saw_alice'] else 'no', r['bob_body']))


if __name__ == '__main__':
    main()
