"""Desktop preview of every note at phone width, with the app's own CSS: python tools/preview.py"""
import json, re, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
src = (R / 'app/src/main/java/com/lexflow/widget/NoteCss.java').read_text(encoding='utf-8')
block = src.split('CSS = ""', 1)[1].rsplit('";', 1)[0] + '"'
css = ''.join(s.replace('\\"', '"') for s in re.findall(r'"((?:[^"\\]|\\.)*)"', block))
notes = json.load(open(R / 'notes.json', encoding='utf-8'))['notes']
pages = ['<section class="card" data-id="%s"><div class="page"><header><span class="tag">%s</span><h1>%s</h1></header><article>%s</article></div></section>'
         % (n['id'], n['type'], n['title'], n['html']) for n in notes]
html = ('<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="../app/src/main/assets/katex.css"><style>' + css
        + '</style><style>body{padding:0!important;background:#eee}.card{width:384px;margin:10px;display:inline-block;vertical-align:top;overflow:hidden;background:#F9F8F5}.page{padding:20px}</style></head><body>'
        + ''.join(pages) + '</body></html>')
(R / 'preview').mkdir(exist_ok=True)
(R / 'preview/all.html').write_text(html, encoding='utf-8')
print(len(notes), 'notes -> preview/all.html')
