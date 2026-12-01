#!/usr/bin/env python3
"""预览站（GitHub Pages /tools/ 子路径）线上体检。

不是 CI 门禁（CI 里放网络断言会因 CDN 600s 缓存 + 网络抖动随机变红），
而是部署完成后手动（或定时）跑的「线上真实生效」确认脚本。

用法：
    python scripts/verify_preview_live.py            # 默认查 https://dicompnet.github.io/tools/
    python scripts/verify_preview_live.py --base https://dicompnet.github.io/tools/

检查口径（全部 2026-11-30 预览站 404 事故点）：
  1. sitemap.html 可访问，且工具链接为相对 tools/...（不含绝对 href="/）
  2. zh-tw/sitemap.html 可访问，且工具链接为 ../tools/...（不含绝对 href="/）
  3. 404 页含运行时子路径适配（_tbFixLinks）
  4. 代表性工具页真实落地 200（sitemap 链接形态正确性的端到端证明）
  5. 简体首页 / zh-tw 首页 200
"""
import argparse
import io
import re
import sys
import urllib.request

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

FAILURES = []


def fetch(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": "toolbox-subpath-check/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read().decode("utf-8", errors="replace")


def check(name, ok, detail):
    print(("  ✅ " if ok else "  ❌ ") + name + ": " + detail)
    if not ok:
        FAILURES.append(name + ": " + detail)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="https://dicompnet.github.io/tools/",
                    help="预览站根 URL（以 / 结尾）")
    args = ap.parse_args()
    base = args.base.rstrip("/") + "/"

    # 1. 简体 sitemap
    try:
        st, body = fetch(base + "sitemap.html")
        abs_n = len(re.findall(r'href="/', body))
        rel_n = len(re.findall(r'href="tools/', body))
        check("sitemap.html", st == 200 and abs_n == 0 and rel_n >= 4000,
              f"HTTP {st}, abs:/={abs_n}, rel tools/={rel_n}")
    except Exception as e:
        check("sitemap.html", False, "请求失败: %s" % e)

    # 2. zh-tw sitemap
    try:
        st, body = fetch(base + "zh-tw/sitemap.html")
        abs_n = len(re.findall(r'href="/', body))
        up_n = len(re.findall(r'href="\.\./', body))
        check("zh-tw/sitemap.html", st == 200 and abs_n == 0 and up_n >= 4000,
              f"HTTP {st}, abs:/={abs_n}, rel ../={up_n}")
    except Exception as e:
        check("zh-tw/sitemap.html", False, "请求失败: %s" % e)

    # 3. 404 页运行时适配
    try:
        st, body = fetch(base + "404.html")
        ok = st == 200 and "_tbFixLinks" in body and "tb-404-home" in body
        check("404.html 运行时适配", ok, f"HTTP {st}, _tbFixLinks={'_tbFixLinks' in body}")
    except Exception as e:
        check("404.html 运行时适配", False, "请求失败: %s" % e)

    # 4. 代表性工具页（sitemap 链接落地 = 端到端证明）
    for path in ("tools/it/json-formatter.html", "tools/fitness/running-calories.html"):
        try:
            st, _ = fetch(base + path)
            check(f"工具页 {path}", st == 200, f"HTTP {st}")
        except Exception as e:
            check(f"工具页 {path}", False, "请求失败: %s" % e)

    # 5. 首页
    for path in ("", "zh-tw/index.html"):
        try:
            st, _ = fetch(base + path)
            label = "首页" if path == "" else path
            check(label, st == 200, f"HTTP {st}")
        except Exception as e:
            check(label, False, "请求失败: %s" % e)

    print()
    if FAILURES:
        print("❌ 预览站体检失败（%d 项）：" % len(FAILURES))
        for f in FAILURES:
            print("  - " + f)
        sys.exit(1)
    print("✅ 预览站体检通过：子路径链接全部生效")


if __name__ == "__main__":
    main()
