"""Fix sitemap.html links for subpath deployment (GitHub Pages /tools/).

Idempotent. Safe to rerun after every `_build.py` and after every upstream sync.
Works on BOTH sitemap.html (root) and zh-tw/sitemap.html (nested).

- Root sitemap.html: absolute /... → relative (tools/..., css/..., favicon.svg...)
- zh-tw/sitemap.html: absolute /zh-tw/... → ../..., absolute /... → ../...
"""
import re, io, sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')


def fix_root(path):
    c = open(path, encoding='utf-8').read()
    # 资源引用（css/js/favicon/logo）→ 相对路径
    for a, b in [
        ('href="/favicon.svg"', 'href="favicon.svg"'),
        ('href="/favicon.ico"', 'href="favicon.ico"'),
        ('href="/apple-touch-icon.png"', 'href="apple-touch-icon.png"'),
        ('href="/manifest.json"', 'href="manifest.json"'),
        ('href="/css/site-chrome.css"', 'href="css/site-chrome.css"'),
        ('href="/css/sitemap.css"', 'href="css/sitemap.css"'),
        ('href="/css/home-categories.css"', 'href="css/home-categories.css"'),
        ('src="/js/common.js"', 'src="js/common.js"'),
        ('src="/js/i18n.js"', 'src="js/i18n.js"'),
        ('src="/js/sitemap.js"', 'src="js/sitemap.js"'),
        ('src="/js/analytics.js"', 'src="js/analytics.js"'),
        ('src="/js/toolbox-stub.js"', 'src="js/toolbox-stub.js"'),
    ]:
        c = c.replace(a, b)
    # 返回首页
    c = c.replace('href="/"', 'href="index.html"')
    # XML sitemap
    c = c.replace('href="/sitemap.xml"', 'href="sitemap.xml"')
    # 工具页链接 /tools/xxx.html → tools/xxx.html（相对）
    c = re.sub(r'href="/tools/([^"]+)"', r'href="tools/\1"', c)
    open(path, 'w', encoding='utf-8', newline='\n').write(c)
    return c


def fix_tw(path):
    """zh-tw/sitemap.html: every absolute /... → ../..."""
    c = open(path, encoding='utf-8').read()
    # 先把 /zh-tw/tools/... → ../tools/...
    c = re.sub(r'href="/zh-tw/tools/([^"]+)"', r'href="../tools/\1"', c)
    # /zh-tw/index.html → ../index.html
    c = re.sub(r'href="/zh-tw/([^"]+)"', r'href="../\1"', c)
    # 其余 /... → ../...
    c = re.sub(r'href="/([^"]*)"', r'href="../\1"', c)
    c = re.sub(r'src="/([^"]*)"', r'src="../\1"', c)
    open(path, 'w', encoding='utf-8', newline='\n').write(c)
    return c


for path, fn in [('sitemap.html', fix_root), ('zh-tw/sitemap.html', fix_tw)]:
    try:
        c = fn(path)
    except FileNotFoundError:
        print(f'{path}: not found, skip')
        continue
    hrefs = re.findall(r'href="([^"]+)"', c)
    srcs = re.findall(r'src="([^"]+)"', c)
    abs_h = [h for h in hrefs if h.startswith('/')]
    abs_s = [s for s in srcs if s.startswith('/')]
    rel_up = [h for h in hrefs if h.startswith('../')]
    rel_tool = [h for h in hrefs if h.startswith('tools/')]
    print(f'{path}: abs_href /:{len(abs_h)} abs_src /:{len(abs_s)} rel ../:{len(rel_up)} rel tools/:{len(rel_tool)}')
    if abs_h[:3] or abs_s[:3]:
        print(f'  WARN abs remaining: href={abs_h[:3]} src={abs_s[:3]}')
