#!/usr/bin/env python3
"""Guard: every indexable HTML page (except Google verification) is in sitemap.xml;
no noindex page is in sitemap.xml."""
import os,re,sys
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sm=open(os.path.join(root,'sitemap.xml')).read()
urls=set(re.findall(r'<loc>([^<]+)</loc>',sm))
def url_of(rel):
    p=rel.replace(os.sep,'/')
    if p=='index.html': return 'https://tawffik.github.io/'
    if p.endswith('/index.html'): return 'https://tawffik.github.io/'+p[:-10]
    return 'https://tawffik.github.io/'+p
missing=[]; bad=[]
for r,dirs,files in os.walk(root):
    dirs[:]=[d for d in dirs if d!='.git']
    for f in files:
        if not f.endswith('.html'): continue
        rel=os.path.relpath(os.path.join(r,f),root)
        txt=open(os.path.join(r,f),errors='ignore').read()
        noindex=bool(re.search(r'name=["\']robots["\'][^>]*noindex',txt,re.I))
        u=url_of(rel)
        if noindex and u in urls: bad.append(rel)
        if not noindex and u not in urls and not rel.startswith('google'): missing.append(rel)
print(f'sitemap_urls={len(urls)} missing_indexable={len(missing)} noindex_in_sitemap={len(bad)}')
for m in missing+bad: print('FAIL',m)
sys.exit(1 if missing or bad else 0)
