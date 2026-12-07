#!/usr/bin/env python3
"""Prints length and SHA-256 prefix of the normalised text of each built medical page's
locked content (article, minus image placeholders and the Next card), to compare
with the same measure taken from the live site."""
import hashlib, re, sys, html
from pathlib import Path
from html.parser import HTMLParser

class Grab(HTMLParser):
    def __init__(s): super().__init__(); s.depth=0; s.skip=0; s.out=[]
    def handle_starttag(s,t,a):
        a=dict(a); c=a.get('class','')
        if t in ('img','br','input','hr','meta','link','source','wbr'):
            if s.depth and t=='br': s.out.append(' ')
            return
        if s.depth: 
            s.depth+=1
            if s.skip or 'next-card' in c or 'figure-placeholder' in c: s.skip+=1
            if t=='br': s.out.append(' ')
        elif t=='article': s.depth=1
    def handle_startendtag(s,t,a):
        if s.depth and t=='br': s.out.append(' ')
    def handle_endtag(s,t):
        if s.depth:
            if s.skip: s.skip-=1
            s.depth-=1
    def handle_data(s,d):
        if s.depth and not s.skip: s.out.append(' '+d+' ')
pages=sys.argv[1:]
for p in pages:
    g=Grab(); g.feed((Path('dist')/p/'index.html').read_text())
    n=re.sub(r'\s+','',html.unescape(''.join(g.out)))
    print(p, len(n), hashlib.sha256(n.encode()).hexdigest()[:12])
