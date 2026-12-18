from pathlib import Path
from html import escape
from datetime import date
from urllib.parse import quote
from markdown_it import MarkdownIt
import shutil
import re
import subprocess

root = Path(__file__).resolve().parent
out = root / 'preview'
out.mkdir(exist_ok=True)
md = MarkdownIt('commonmark', {'html': False})
for name in ['style.css', 'fonts/Hanken.woff2', 'fonts/OFL.txt',
             'assets/img/portrait/small.jpg', 'assets/pdf/Hongtao-Zhong-CV.pdf']:
    source = root.parent if name.startswith('assets/') else root
    shutil.copy(source / name, out / Path(name).name)

def page(file, title, body):
    active = 'blogs.html' if file.startswith('post-') else file
    links = [('index.html','Home'), ('research.html','Research'),
             ('blogs.html','Blog'), ('life.html','Life')]
    nav = '<nav aria-label="Main">'
    for url, label in links:
        current = ' aria-current="page"' if active == url else ''
        nav += f'<a href="{url}"{current}>{label}</a>'
    nav += '</nav>'
    viewer = ''
    if file in ('index.html','life.html'):
        viewer = """<dialog aria-label="Photo viewer">
<button class="close" aria-label="Close">×</button><img alt="">
<footer><button class="prev" aria-label="Previous photo">←</button>
<output></output><button class="next" aria-label="Next photo">→</button></footer>
</dialog><script src="viewer.js"></script>"""
    (out / file).write_text(f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)}</title><link rel="stylesheet" href="style.css">
<body><main>{nav}{body}</main>{viewer}</body></html>""", encoding='utf8')

def dated(path):
    day = date.fromisoformat(path.name[:10])
    return f'<time datetime="{day}">{day:%b} {day.day}, {day.year}</time>'

def media(path):
    folder = out / path.parent.name
    folder.mkdir(exist_ok=True)
    shutil.copy(path, folder / path.name)
    return folder.name + '/' + quote(path.name)

formats = {'.jpg','.jpeg','.webp','.png','.avif'}
shutil.copy(root/'viewer.js',out/'viewer.js')
strip, gallery = [], []
featured = ['2025-07-16_185836.webp', '2025-07-17_233132.webp',
            '2025-11-01_164310.webp', '2025-07-17_164751.webp']
photos = sorted((root/'photos').iterdir(), reverse=True)
photos.sort(key=lambda p: featured.index(p.name) if p.name in featured else len(featured))
for path in photos:
    if path.suffix.lower() not in formats:
        continue
    caption = escape(re.sub(r'^_\d{6}(?=$|[ _-])', '', path.stem[10:]).strip(' _-'))
    url = media(path)
    thumb = path.parent/'thumbs'/path.name
    src = media(thumb) if thumb.exists() else url
    link = f'<a class="photo" href="{url}"><img src="{src}" alt="{caption or path.stem[:10]}" loading="lazy"></a>'
    strip.append(link)
    gallery.append(f'<figure>{link}<figcaption>{dated(path)} {caption}</figcaption></figure>')
page('life.html', 'Life', '<h1>Life</h1><div class="gallery">' +
     (''.join(gallery) or '<p>No photos yet.</p>') + '</div>')

cards, rows = [], []
def render_post(body):
    if r'\(' not in body and r'\[' not in body:
        return md.render(body)
    for delimiter, marker in zip('()[]', ('$', '$', '$$', '$$')):
        body = body.replace('\\' + delimiter, marker)
    return subprocess.check_output(
        ['pandoc', '-f', 'markdown-smart-raw_html-raw_tex', '--mathml', '-t', 'html5'],
        input=body, encoding='utf8')

for path in sorted((root/'posts').glob('*.md'), reverse=True):
    first, _, body = path.read_text(encoding='utf-8-sig').strip().partition('\n')
    title = escape(first.removeprefix('# ').strip())
    file = 'post-' + path.stem + '.html'
    link = quote(file)
    cover = next((p for p in path.parent.iterdir()
                  if p.stem == path.stem and p.suffix.lower() in formats), None)
    pic = f'<img src="{media(cover)}" alt="">' if cover else ''
    stamp = dated(path)
    date_line, _, rest = body.strip().partition('\n')
    if re.fullmatch(r'[A-Z][a-z]{2} \d{1,2}, \d{4}', date_line):
        stamp = f'<time>{date_line}</time>'
        body = rest
    page(file, first.lstrip('# '), f'<article><a href="blogs.html">All posts</a><h1>{title}</h1>{stamp}{pic}{render_post(body)}</article>')
    rows.append(f'<a class="row" href="{link}">{stamp}<strong>{title}</strong></a>')
    summary = '' if body.lstrip().startswith('#') else escape(body.strip().partition('\n')[0])
    cards.append(f'<a class="card" href="{link}">{pic}{stamp}<h3>{title}</h3><p>{summary}</p></a>')
page('blogs.html','Blog','<h1>Blog</h1>'+(''.join(rows) or '<p>No posts yet.</p>'))

research = (root.parent/'_pages/research.md').read_text(encoding='utf8').split('---',2)[2]
experience = md.render(research.replace('## ', '### '))
publications = md.render((root/'publications.md').read_text(encoding='utf8'))
page('research.html', 'Research', f"""
<div class="research">
<h1>Research</h1>
<div class="jump"><a href="#experience">Research Experience</a><a href="#publications">Publications</a></div>
<h2 id="experience">Research Experience</h2>
{experience}
<h2 id="publications">Publications</h2>
{publications}
</div>
""")

bio = md.render((root/'bio.md').read_text(encoding='utf8'))
slots = ''.join(strip[:4]) or ''.join(f'<span>Photo 0{i}</span>' for i in range(1,5))
if not cards:
    cards = [f'<div class="card"><span>{label}</span></div>'
             for label in ('Featured post','Post 02','Post 03')]
blog = cards[0] + '<div class="side">' + ''.join(cards[1:3]) + '</div>'
page('index.html','Hongtao Zhong',f"""
<section>
<img class="portrait" src="small.jpg" alt="Hongtao Zhong">
<h1>Hongtao Zhong</h1>
<div class="contact"><a href="mailto:zhonght23@mails.tsinghua.edu.cn">Email</a>
<a href="Hongtao-Zhong-CV.pdf">CV ↗</a></div>
<div class="bio">{bio}
<p>Read more about my <a href="research.html#experience">research experience</a>
and <a href="research.html#publications">publications</a>.</p></div>
</section>
<header><h2>Life</h2><a href="life.html">All photos →</a></header>
<div class="strip">{slots}</div>
<header><h2>Blog</h2><a href="blogs.html">All posts →</a></header>
<div class="features">{blog}</div>{''.join(rows[3:8])}
""")

# Keep existing bookmarks and the original PDF URL working.
(out/'assets/pdf').mkdir(parents=True, exist_ok=True)
shutil.copy(out/'Hongtao-Zhong-CV.pdf', out/'assets/pdf')
for route, target in {'research': 'research.html', 'publications': 'research.html#publications',
                      'cv': 'Hongtao-Zhong-CV.pdf', 'blog': 'blogs.html'}.items():
    (out/route).mkdir(exist_ok=True)
    (out/route/'index.html').write_text(
        f'<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="0; url=../{target}">'
        f'<title>Hongtao Zhong</title><a href="../{target}">Continue</a>', encoding='utf8')
