"""Fix sitemap.html links for subpath deployment."""
import re, os

path = 'sitemap.html'
c = open(path, encoding='utf-8').read()

# 1. 资源引用（css/js/favicon/logo）→ 相对路径
c = c.replace('href="/favicon.svg"', 'href="favicon.svg"')
c = c.replace('href="/favicon.ico"', 'href="favicon.ico"')
c = c.replace('href="/apple-touch-icon.png"', 'href="apple-touch-icon.png"')
c = c.replace('href="/manifest.json"', 'href="manifest.json"')
c = c.replace('href="/css/site-chrome.css"', 'href="css/site-chrome.css"')
c = c.replace('href="/css/sitemap.css"', 'href="css/sitemap.css"')
c = c.replace('href="/css/home-categories.css"', 'href="css/home-categories.css"')
c = c.replace('src="/js/common.js"', 'src="js/common.js"')
c = c.replace('src="/js/i18n.js"', 'src="js/i18n.js"')
c = c.replace('src="/js/sitemap.js"', 'src="js/sitemap.js"')
c = c.replace('src="/js/analytics.js"', 'src="js/analytics.js"')

# 2. 返回首页链接 → 相对
c = c.replace('href="/"', 'href="index.html"')

# 3. XML sitemap 链接 → 相对
c = c.replace('href="/sitemap.xml"', 'href="sitemap.xml"')

# 4. 工具页链接 /tools/xxx.html → tools/xxx.html（相对）
# 注意：要在上面所有替换之后做，避免误伤
c = re.sub(r'href="/tools/([^"]+)"', r'href="tools/\1"', c)

open(path, 'w', encoding='utf-8', newline='\n').write(c)

# 验证
hrefs = re.findall(r'href="([^"]+)"', c)
abs_root = [h for h in hrefs if h.startswith('/')]
rel = [h for h in hrefs if not h.startswith('http') and not h.startswith('/') and not h.startswith('#')]
print(f'total: {len(hrefs)}, abs/: {len(abs_root)}, rel: {len(rel)}')
print('abs remaining:', abs_root[:10])
print('rel sample:', rel[:5])
