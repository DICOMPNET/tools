#!/usr/bin/env python3
"""子路径部署链接形态不变量门禁（防 2026-11-30 预览站全量 404 复发）。

背景：_build.py 每次会把 sitemap.html / zh-tw/sitemap.html 生成为绝对路径
（href="/tools/..."、href="/favicon.svg"），在 GitHub Pages 子路径 /tools/ 下
会全部 404。fix_absolute_asset_paths.py 与 _fix_sitemap_subpath.py 是两道
事后补丁；本门禁断言「补丁已生效」，一旦某轮构建/同步漏跑补丁，立刻在 CI 变红。

断言口径（与 _fix_sitemap_subpath.py 产出一致）：
  sitemap.html        : href="/ 计数 == 0；href="tools/ 计数 >= 4000
  zh-tw/sitemap.html  : href="/ 计数 == 0；href="../  计数 >= 4000
  404.html            : 含 _tbFixLinks（运行时子路径适配脚本已注入）
  zh-tw/404.html      : 同上
"""
import io
import re
import sys
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]

failures = []


def count(pattern, text):
    return len(re.findall(pattern, text))


def check(name, ok, detail):
    if ok:
        print(f"  ✅ {name}: {detail}")
    else:
        failures.append(f"{name}: {detail}")
        print(f"  ❌ {name}: {detail}")


# 1. 简体 sitemap
sm = ROOT / "sitemap.html"
if not sm.is_file():
    failures.append("sitemap.html 不存在")
else:
    t = sm.read_text(encoding="utf-8")
    abs_n = count(r'href="/', t)
    rel_n = count(r'href="tools/', t)
    check("sitemap.html 无绝对 / 链接", abs_n == 0, f"abs:/ = {abs_n}（期望 0）")
    check("sitemap.html 工具链接为相对", rel_n >= 4000, f"rel tools/ = {rel_n}（期望 >= 4000）")

# 2. 繁体 sitemap（../ 前缀）
zh = ROOT / "zh-tw" / "sitemap.html"
if not zh.is_file():
    failures.append("zh-tw/sitemap.html 不存在")
else:
    t = zh.read_text(encoding="utf-8")
    abs_n = count(r'href="/', t)
    abs_src = count(r'src="/', t)
    up_n = count(r'href="\.\./', t)
    check("zh-tw/sitemap.html 无绝对 / 链接", abs_n == 0 and abs_src == 0,
          f"abs href/ = {abs_n}, abs src/ = {abs_src}（期望均 0）")
    check("zh-tw/sitemap.html 工具链接为 ../ 相对", up_n >= 4000, f"rel ../ = {up_n}（期望 >= 4000）")

# 3. 404 页运行时子路径适配
for p in ("404.html", "zh-tw/404.html"):
    fp = ROOT / p
    if not fp.is_file():
        failures.append(f"{p} 不存在")
        continue
    t = fp.read_text(encoding="utf-8")
    has_fix = "_tbFixLinks" in t and "tb-404-home" in t
    check(f"{p} 含运行时子路径适配", has_fix,
          "_tbFixLinks + tb-404-home" if has_fix else "缺少 _tbFixLinks / tb-404-home")

print()
if failures:
    print("❌ 子路径链接形态门禁失败（%d 项）：" % len(failures))
    for f in failures:
        print("  - " + f)
    print("提示：先跑 scripts/fix_absolute_asset_paths.py --apply 与 scripts/_fix_sitemap_subpath.py，")
    print("      再重跑本门禁。两道补丁必须在 _build.py 之后执行（run_gates.py 已内置该顺序）。")
    sys.exit(1)
print("✅ 子路径链接形态门禁通过（sitemap/404 均为子路径适配形态）")
