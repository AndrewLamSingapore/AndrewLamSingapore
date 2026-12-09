"""Narrow Portal rendering hardening, disposable checkout only."""
from pathlib import Path
import sys
root=Path(sys.argv[1])
def modify(path, changes):
    p=root/path
    s=p.read_text()
    for old,new,count in changes:
        assert s.count(old)==count,(path,old[:70],s.count(old))
        s=s.replace(old,new)
    p.write_text(s)
tick=chr(96)
expr=lambda s: "$"+chr(123)+s+chr(125)
link=lambda url: tick+'<a href="'+expr(url)+'" target="_blank" rel="noopener noreferrer">'+expr("esc(s.title)")+'</a>'+tick
helper="function safeSourceUrl(value){try{const u=new URL(String(value));return u.protocol==='https:'&&!u.username&&!u.password?u.href:null}catch{return null}}function sourceMarkup(s){const href=safeSourceUrl(s.url);return href?"+link("esc(href)")+":"+tick+"<span>"+expr("esc(s.title)")+" (link unavailable)</span>"+tick+"}function badge(a)"
modify("v2.js",[
    ("function badge(a)",helper,1),
    (expr("a.year"),expr("esc(a.year)"),3),
    ("a.sources.map(s=>"+link("esc(s.url)")+")","a.sources.map(sourceMarkup)",1),
])
modify("evidence-lab.js",[
    ("  function render(report) {","  function resultName(value) { return ['MATCH','MISMATCH','UNKNOWN','UNSUPPORTED'].includes(value) ? value : 'UNKNOWN'; }\n  function render(report) {",1),
    ("counts[item.result] = (counts[item.result] || 0) + 1","counts[resultName(item.result)] += 1",1),
    ("item.result.toLowerCase()","resultName(item.result).toLowerCase()",1),
    ("escape(item.result)","escape(resultName(item.result))",1),
])
