#!/usr/bin/env python3
"""A cache keyed on the path only, and a handler that varies its output on a
query parameter the key does not include.

  python3 cachekey_probe.py
"""
CACHE = {}
PAGES = {'en': 'welcome', 'fr': 'bienvenue', 'ar': 'ahlan'}


def handle(path, params):
    lang = params.get('lang', 'en')
    return PAGES.get(lang, 'welcome')


def fetch(path, params, key_mode):
    key = path if key_mode == 'path only' else path + '?' + '&'.join(
        '%s=%s' % (k, params[k]) for k in sorted(params))
    hit = key in CACHE
    if not hit:
        CACHE[key] = handle(path, params)
    return CACHE[key], hit


def main():
    print('%-12s %-18s %-8s %s' % ('cache key', 'request', 'cache', 'body'))
    for key_mode in ('path only', 'path + query'):
        CACHE.clear()
        for params in ({'lang': 'en'}, {'lang': 'fr'}, {'lang': 'en'}):
            body, hit = fetch('/home', params, key_mode)
            print('%-12s %-18s %-8s %s' % (key_mode, 'lang=' + params['lang'],
                                            'HIT' if hit else 'miss', body))
        print()


if __name__ == '__main__':
    main()
