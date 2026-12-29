#!/usr/bin/env python3
"""Apply content-quality.json: front door flagship/series, demote notes, archive noindex.
No deletion. Duplicate knowledge writeups redirect to Writing flagships.

ONE-TIME applier, already applied 2026-12-27 (PR #5). Do NOT re-run:
its sitemap step drops every demote/archive URL, which would undo
PR #17 sitemap coverage (95 indexable URLs, incl. 19 method notes +
9 knowledge pages) and revert sitemap 95 -> 66. Guards to run instead:
check_sitemap_coverage.py, check_sitemap_meta.py, check_sitemap_lastmod.py."""
import json, os, re, sys
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
items=json.load(open(os.path.join(ROOT,'content-quality.json')))['items']
def slug(p):
    b=os.path.basename(p)[:-3]
    return re.sub(r'^\d{4}-\d{2}-\d{2}-','',b)
writing={slug(i['path']):i['class'] for i in items if i['path'].startswith('writing/')}
knowledge={i['path']:i['class'] for i in items if i['path'].startswith('knowledge/')}
pages={i['path']:i['class'] for i in items if not i['path'].startswith(('writing/','knowledge/','labs/'))}
def read(p): return open(os.path.join(ROOT,p)).read()
def write(p,s): open(os.path.join(ROOT,p),'w').write(s)
def noindex(html):
    if 'name="robots"' in html:
        return re.sub(r'<meta name="robots" content="[^"]*">','<meta name="robots" content="noindex,follow">',html,count=1)
    return html.replace('<meta name="viewport"','<meta name="robots" content="noindex,follow"><meta name="viewport"',1) if '<meta name="viewport"' in html else html.replace('</title>','</title><meta name="robots" content="noindex,follow">',1)
def banner(html,text,link='/writing/'):
    if 'data-quality-banner' in html: return html
    b=f'<div data-quality-banner style="border:1px solid #ff6b35;padding:12px;margin:16px;border-radius:8px">{text} <a href="{link}">Writing index</a></div>'
    return html.replace('<body>', '<body>'+b,1) if '<body>' in html else b+html

before={}
# Writing index partition
html=read('writing/index.html'); lines=html.splitlines(True)
cards=[]; rest=[]
for ln in lines:
    m=re.search(r'<a class="pc[^"]*" href="/writing/([^/]+)/"',ln)
    if m and m.group(1) in writing: cards.append((m.group(1),ln))
    else: rest.append(ln)
before['writing_cards']=len(cards)
front=[c for s,c in cards if writing[s] in ('keep flagship','keep series')]
notes=[c for s,c in cards if writing[s]=='demote notes']
arch=[s for s,c in cards if writing[s]=='archive']
# insert after search controls line (first rest line containing wsearch) + heading before notes at end before scripts
out=[]; inserted=False
for ln in rest:
    out.append(ln)
    if not inserted and 'id="wsearch"' in ln:
        out.append(f'<p>Front door: {len(front)} flagship/series pieces. {len(notes)} method notes are below; {len(arch)} archived pieces are unlisted and noindex.</p>\n')
        out.extend(front); inserted=True
# notes before first script near end: append before </body>
html2=''.join(out)
notes_html='<h2 class="sec" id="notes">Method notes</h2><p>Demoted by the 2026-12-27 quality audit: useful notes/rig appendices, not front-door articles.</p>\n'+''.join(notes)
html2=html2 if 'id="notes"' in html2 else (html2.replace('</body>',notes_html+'</body>',1) if '</body>' in html2 else html2+notes_html)
html2=html2.replace('Search 61 pieces','Search 54 pieces').replace('61 pieces','35 flagship/series pieces')
write('writing/index.html',html2)
# Writing pages
for s,cls in writing.items():
    p=f'writing/{s}/index.html'
    if not os.path.exists(os.path.join(ROOT,p)): continue
    h=read(p)
    if cls=='archive': h=banner(noindex(h),'Archived 2026-12-27 quality audit: unlisted and noindex until rewritten with proof.')
    elif cls=='demote notes': h=banner(h,'Method note (demoted 2026-12-27): rig appendix, not a front-door article.')
    write(p,h)
# Knowledge + pages
redirects={'knowledge/writeups/report-integrity-gate/index.html':'/writing/gating-ai-security-agents-report-integrity/',
'knowledge/writeups/contract-ci-negative-tests/index.html':'/writing/zero-budget-contract-ci-negative-tests/',
'knowledge/writeups/aixcc-postmortem/index.html':'/writing/aixcc-143-hours-autonomous-hacking-report-integrity/'}
for p,cls in {**knowledge,**pages}.items():
    if not os.path.exists(os.path.join(ROOT,p)): continue
    h=read(p)
    if p in redirects:
        tgt=redirects[p]
        if 'http-equiv="refresh"' not in h:
            h=h.replace('</title>',f'</title><meta http-equiv="refresh" content="0; url={tgt}"><link rel="canonical" href="https://tawffik.github.io{tgt}">',1)
        h=banner(noindex(h),'Duplicate archived; redirecting to the flagship version.',tgt)
    elif cls in ('archive','delete candidate'):
        h=banner(noindex(h),'Archived 2026-12-27 quality audit: unlisted and noindex until rewritten with proof. No deletion without owner decision.','/knowledge/')
    elif cls=='demote notes':
        h=banner(h,'Method note (demoted 2026-12-27): appendix, not front-door proof.','/knowledge/')
    write(p,h)
# Knowledge index: strip anchors to archive/delete
h=read('knowledge/index.html'); before['knowledge_index_archive_links']=0
for p,cls in knowledge.items():
    if cls in ('archive','delete candidate'):
        url='/'+p.replace('index.html',''); rel=p[len('knowledge/'):].replace('index.html','')
        h2=re.sub(r'<a [^>]*href="(?:'+re.escape(url)+'|'+re.escape(rel)+r')"[^>]*>.*?</a>','',h,flags=re.S)
        if h2!=h: before['knowledge_index_archive_links']+=1; h=h2
write('knowledge/index.html',h)
# Labs index: add flagship/series rig cards (GitHub tree for rigs without page)
h=read('labs/index.html')
if 'android-fixture' not in h:
    gh='https://github.com/Tawffik/Tawffik.github.io/tree/main/labs/'
    cards_html=''.join(f'<a class="card" href="{gh}{n}"><h3>{n}</h3><p>{d}</p></a>' for n,d in [
      ('android-fixture','Flagship rig: vulnerable/fixed APK fixture with scorecard.'),
      ('secret-gate','Flagship rig: secret-scanner gate with held-out corpus.'),
      ('runbook','Series rig: scoring runbook cited by Writing.'),
      ('records-unit','Series rig: records freshness unit.'),
      ('pretext-controls','Series rig: pretext controls probe.')])
    h=h.replace('<a class="card" href="/casebook/">',cards_html+'<a class="card" href="/casebook/">',1)
    h=h.replace('</body>','<p>Demoted rigs stay as evidence appendices linked from Writing; live-check is archived (orphan, no consumer).</p></body>',1)
write('labs/index.html',h)
# live-check archive note
p='labs/live-check/README.md'
if not os.path.exists(os.path.join(ROOT,p)):
    write(p,'# live-check — ARCHIVED\n\nArchived 2026-12-27 quality audit: orphan rig, no inbound Writing citation, consumer unproven. Kept, not deleted.\n')
# Sitemap: drop demote/archive/delete URLs
h=read('sitemap.xml'); before['sitemap']=h.count('<loc>')
drop=set()
for s,cls in writing.items():
    if cls not in ('keep flagship','keep series'): drop.add(f'https://tawffik.github.io/writing/{s}/')
for p,cls in {**knowledge,**pages}.items():
    if cls not in ('keep flagship','keep series'): drop.add('https://tawffik.github.io/'+p.replace('index.html',''))
h=re.sub(r'\s*<url><loc>([^<]+)</loc>.*?</url>',lambda m:'' if m.group(1) in drop else m.group(0),h,flags=re.S)
write('sitemap.xml',h); after_sitemap=h.count('<loc>')
# Feeds: flagship/series only
for fp in ('feed.xml','writing/feed.xml'):
    h=read(fp); before[fp]=h.count('<item>')
    def keep(m):
        link=re.search(r'<link>([^<]+)</link>',m.group(0))
        s=link.group(1).rstrip('/').split('/')[-1] if link else ''
        return m.group(0) if writing.get(s) in ('keep flagship','keep series') else ''
    h=re.sub(r'<item>.*?</item>',keep,h,flags=re.S); write(fp,h)
# Home stats
h=read('index.html')
h=h.replace('<b>61</b><span>writing pieces (7 flagship + 54 notes, latest 2026-12-17)</span>','<b>35</b><span>flagship/series writing pieces (19 notes demoted, 7 archived, latest 2026-12-17)</span>')
h=re.sub(r'<b>55</b><span>knowledge pages[^<]*</span>','<b>17</b><span>knowledge series pages (rest demoted/archived)</span>',h)
write('index.html',h)
print(json.dumps({'before':before,'front':len(front),'notes':len(notes),'archived_writing':len(arch),'sitemap_after':after_sitemap,
 'feed_after':read('feed.xml').count('<item>'),'noindex_pages':sum(1 for root,_,fs in os.walk(ROOT) for f in fs if f=='index.html' and 'noindex' in open(os.path.join(root,f),errors='ignore').read())},indent=1))
