from pathlib import Path
import json, re
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
root=Path(__file__).resolve().parents[1]
class Links(HTMLParser):
    def __init__(self): super().__init__(); self.links=[]
    def handle_starttag(self,tag,attrs):
        for k,v in attrs:
            if k in ('src','href') and v: self.links.append(v)
for page in root.rglob('*.html'):
    p=Links();p.feed(page.read_text(encoding='utf-8'))
    for ref in p.links:
        u=urlsplit(ref)
        if u.scheme or u.netloc or not u.path: continue
        path=(page.parent/unquote(u.path)).resolve()
        assert path.is_relative_to(root),ref
        assert (path/'index.html' if path.is_dir() else path).is_file(),(page,ref)
cat=json.loads((root/'english/courses/catalog.json').read_text(encoding='utf-8'))
assert cat['schema']=='real-english-catalog-v1'
ids=set()
for row in cat['courses']:
    assert re.fullmatch(r'[a-z0-9][a-z0-9-]{0,63}',row['id']) and row['id'] not in ids
    ids.add(row['id']); c=json.loads((root/'english/courses'/ (row['id']+'.json')).read_text(encoding='utf-8'))
    assert all(c[k]==row[k] for k in ('id','title','subtitle','category','videoId'))
legacy=(root/'english/legacy.html').read_text(encoding='utf-8'); c=json.loads((root/'english/courses/jensen-huang.json').read_text(encoding='utf-8'))
for html_id,key in [('lesson-data','lesson'),('raw-data','raw')]:
    data=re.search(r'<script[^>]*id="'+html_id+r'"[^>]*>(.*?)</script>',legacy,re.S).group(1)
    assert json.loads(data)==c[key]
print('PASS: internal HTML links, catalog consistency, original EP03 lesson/raw equality')
