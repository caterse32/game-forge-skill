#!/usr/bin/env python3
"""game-forge — zero-dependency CLI for generating and validating single-file HTML5 games.

Commands:
    python gamegen.py list
    python gamegen.py new breakout --out my-game --title "我的打砖块"
    python gamegen.py gallery --out playable
    python gamegen.py validate my-game/index.html

Every generated game is one self-contained .html file: no build step, no CDN,
no external assets, works offline by double-clicking or via any static server.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path
from typing import Optional

__version__ = "1.0.0"

ROOT = Path(__file__).resolve().parent
TEMPLATES_DIR = ROOT / "templates"

TEMPLATES: dict[str, dict] = {
    "breakout": {
        "title": "霓虹打砖块",
        "icon": "🧱",
        "tagline": "移动挡板反弹小球，清空砖块过关，连续接球球速越来越快。",
        "tags": ["街机", "反应", "键盘/触屏"],
        "file": "breakout.html",
    },
    "dodger": {
        "title": "星海穿梭",
        "icon": "🚀",
        "tagline": "驾驶飞船穿越陨石带，顺路收集星屑加分，坚持越久越刺激。",
        "tags": ["躲避", "无尽", "触屏友好"],
        "file": "dodger.html",
    },
    "snake": {
        "title": "霓虹贪吃蛇",
        "icon": "🐍",
        "tagline": "经典贪吃蛇加上霓虹视觉，支持键盘、滑动和屏幕方向键。",
        "tags": ["经典", "反应", "滑动"],
        "file": "snake.html",
    },
    "memory": {
        "title": "水果记忆翻牌",
        "icon": "🍓",
        "tagline": "翻开卡片找出所有相同的水果，用最少步数打破自己的纪录。",
        "tags": ["记忆", "休闲", "纯 DOM"],
        "file": "memory.html",
    },
}

PLACEHOLDER_RE = re.compile(r"\{\{\s*[A-Za-z0-9_]+\s*\}\}")


class GameForgeError(Exception):
    """User-facing CLI error."""


# --------------------------------------------------------------------- rendering
def render_template(template_id: str, title: Optional[str] = None) -> str:
    """Return the HTML source for a bundled template with the title filled in."""
    if template_id not in TEMPLATES:
        known = ", ".join(TEMPLATES)
        raise GameForgeError(f"未知模板 '{template_id}'，可选：{known}")
    meta = TEMPLATES[template_id]
    resolved = (title if title is not None else meta["title"]).strip()
    if not resolved:
        raise GameForgeError("标题不能为空")
    if len(resolved) > 80:
        raise GameForgeError("标题过长（最多 80 个字符）")
    source_path = TEMPLATES_DIR / meta["file"]
    if not source_path.is_file():
        raise GameForgeError(f"模板文件缺失：{source_path}")
    text = source_path.read_text(encoding="utf-8")
    return text.replace("{{TITLE}}", html.escape(resolved, quote=False))


def new_game(
    template_id: str,
    out_dir: str | Path,
    title: Optional[str] = None,
    force: bool = False,
) -> Path:
    """Create a playable game at <out_dir>/index.html. Returns the written path."""
    source = render_template(template_id, title)
    out = Path(out_dir).expanduser()
    if out.exists() and not out.is_dir():
        raise GameForgeError(f"输出路径已存在且不是文件夹：{out}")
    target = out / "index.html"
    if target.exists() and not force:
        raise GameForgeError(f"{target} 已存在，使用 --force 覆盖")
    out.mkdir(parents=True, exist_ok=True)
    target.write_text(source, encoding="utf-8")
    return target


def _gallery_page() -> str:
    cards = []
    for tid, meta in TEMPLATES.items():
        tags = "".join(f'<span class="tag">{html.escape(t)}</span>' for t in meta["tags"])
        cards.append(
            f'<a class="card" href="{tid}/index.html">'
            f'<div class="icon">{meta["icon"]}</div>'
            f'<div class="body"><h2>{html.escape(meta["title"])}</h2>'
            f'<p>{html.escape(meta["tagline"])}</p>'
            f'<div class="tags">{tags}</div>'
            f'<span class="play">立即游玩 →</span></div></a>'
        )
    cards_html = "\n      ".join(cards)
    page = """<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>game-forge 小游戏合集</title>
<style>
  :root { color-scheme: dark; }
  * { box-sizing: border-box; }
  body {
    margin: 0; min-height: 100vh; padding: 40px 18px 56px;
    background: radial-gradient(circle at 50% 0%, #221a4d 0%, #0a0a1c 55%, #05050c 100%);
    color: #eef2ff; font-family: system-ui, -apple-system, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
  }
  .wrap { width: min(880px, 100%); margin: 0 auto; }
  header { text-align: center; margin-bottom: 30px; }
  header h1 { margin: 0 0 10px; font-size: clamp(28px, 5vw, 42px); letter-spacing: .02em; }
  header p { margin: 0; color: #a5b4fc; font-size: 14px; line-height: 1.7; }
  .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 16px; }
  .card {
    display: flex; gap: 14px; padding: 20px; border-radius: 20px; text-decoration: none; color: inherit;
    background: rgba(255, 255, 255, .045); border: 1px solid rgba(165, 180, 252, .2);
    box-shadow: 0 14px 40px rgba(30, 27, 75, .35);
    transition: transform .18s ease, border-color .18s ease, background .18s ease;
  }
  .card:hover { transform: translateY(-4px); border-color: rgba(165, 180, 252, .55); background: rgba(255, 255, 255, .075); }
  .icon { font-size: 34px; line-height: 1; flex: none; }
  .body { min-width: 0; }
  .card h2 { margin: 0 0 6px; font-size: 19px; }
  .card p { margin: 0 0 10px; color: #b6c2e8; font-size: 13px; line-height: 1.65; }
  .tags { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 12px; }
  .tag { font-size: 11px; padding: 3px 9px; border-radius: 999px; background: rgba(129, 140, 248, .18); color: #c7d2fe; }
  .play { font-size: 13px; font-weight: 700; color: #67e8f9; }
  footer { margin-top: 30px; text-align: center; font-size: 12px; color: #747fa6; }
</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>game-forge 小游戏合集</h1>
    <p>四款零依赖单文件 HTML5 小游戏 · 打开即玩 · 全部可离线运行</p>
  </header>
  <div class="grid">
      %%CARDS%%
  </div>
  <footer>Generated by game-forge-skill · 每个游戏都是独立单文件，可单独分享</footer>
</div>
</body>
</html>
"""
    return page.replace("%%CARDS%%", cards_html)


def gallery(out_dir: str | Path, force: bool = False) -> tuple[Path, list[Path]]:
    """Render every template into <out_dir>/<id>/index.html plus a hub page."""
    out = Path(out_dir).expanduser()
    if out.exists() and not out.is_dir():
        raise GameForgeError(f"输出路径已存在且不是文件夹：{out}")
    targets = [out / tid / "index.html" for tid in TEMPLATES]
    existing = [p for p in [out / "index.html", *targets] if p.exists()]
    if existing and not force:
        raise GameForgeError(f"{out / 'index.html'} 等文件已存在，使用 --force 覆盖")
    out.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for tid, meta in TEMPLATES.items():
        target = out / tid / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render_template(tid, meta["title"]), encoding="utf-8")
        written.append(target)
    index = out / "index.html"
    index.write_text(_gallery_page(), encoding="utf-8")
    return index, written


# -------------------------------------------------------------------- validation
def validate_html(path: str | Path) -> dict:
    """Static quality checks for a generated single-file HTML5 game."""
    p = Path(path).expanduser()
    if p.is_dir():
        p = p / "index.html"
    result: dict = {
        "path": str(p),
        "ok": False,
        "errors": [],
        "warnings": [],
        "stats": {"bytes": 0, "lines": 0, "scripts": 0},
    }
    errors: list[str] = result["errors"]
    warnings: list[str] = result["warnings"]

    if not p.is_file():
        errors.append("文件不存在")
        return result
    raw = p.read_bytes()
    result["stats"]["bytes"] = len(raw)
    result["stats"]["lines"] = raw.count(b"\n") + 1
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        errors.append(f"不是有效的 UTF-8 文本：{exc}")
        return result

    low = text.lower()
    result["stats"]["scripts"] = len(re.findall(r"<script\b", low))

    if not re.search(r"<!doctype\s+html", low):
        errors.append("缺少 <!doctype html> 声明")
    if not re.search(r"<html\b[^>]*\blang\s*=\s*[\"'][^\"']+[\"']", low):
        errors.append("<html> 缺少 lang 属性")
    if not re.search(r"<meta\b[^>]*\bname\s*=\s*[\"']viewport[\"']", low):
        errors.append("缺少 viewport meta（移动端适配）")

    title_match = re.search(r"<title\b[^>]*>(.*?)</title>", text, re.S | re.I)
    title = re.sub(r"\s+", " ", title_match.group(1)).strip() if title_match else ""
    if not title:
        errors.append("缺少非空的 <title>")
    elif PLACEHOLDER_RE.search(title):
        errors.append("标题占位符尚未替换")

    if PLACEHOLDER_RE.search(text):
        errors.append("仍有未替换的 {{...}} 占位符")

    if not re.search(r"<script\b", low):
        errors.append("缺少内联 <script> 游戏逻辑")
    if not ("<canvas" in low or re.search(r"data-game-root(?:\s|=|>)", low)):
        errors.append("既没有 <canvas> 也没有 data-game-root，未检测到游戏渲染根")

    has_input = re.search(
        r"addEventListener\s*\(\s*[\"'](keydown|keyup|keypress|pointerdown|pointermove|"
        r"pointerup|click|touchstart|mousedown|mouseup)[\"']",
        text,
    ) or re.search(r"\bon(?:click|keydown|pointerdown)\s*=", text)
    if not has_input:
        errors.append("未检测到键盘 / 指针 / 点击输入监听")

    has_loop = re.search(r"\b(requestAnimationFrame|setTimeout|setInterval)\s*\(", text)
    if not has_loop:
        errors.append("未检测到动画或定时循环（requestAnimationFrame / setTimeout / setInterval）")

    if not re.search(r"(再来一局|再来一次|重新开始|再玩一次|play again|restart)", text, re.I):
        errors.append("缺少重新开始 / 再来一局的入口文案")

    # Single-file rule: no external or relative asset loads.
    tag_assets = re.findall(
        r"<(script|img|iframe|audio|video|source|embed|object)\b[^>]*\bsrc\s*=\s*[\"']([^\"']*)[\"']",
        text,
        re.I,
    )
    for tag, value in tag_assets:
        if not value.lower().startswith("data:"):
            errors.append(f"<{tag}> 引用了外部或本地资源（单文件游戏应内联）：{value[:60]}")
    for href in re.findall(r"<link\b[^>]*\bhref\s*=\s*[\"']([^\"']*)[\"']", text, re.I):
        if not href.lower().startswith("data:"):
            errors.append(f"<link> 引用了外部样式或资源：{href[:60]}")
    if re.search(r"@import\b", low):
        errors.append("CSS 中不允许使用 @import")
    for url in re.findall(r"url\(\s*[\"']?([^\"')]+)", text, re.I):
        if not url.strip().lower().startswith("data:"):
            errors.append(f"CSS url() 引用了外部资源：{url.strip()[:60]}")
    if re.search(r"\b(fetch|XMLHttpRequest|WebSocket)\s*\(", text):
        warnings.append("使用了网络 API（fetch / XHR / WebSocket），离线时可能不可用")

    size = len(raw)
    if size > 1_000_000:
        errors.append(f"文件过大（{size / 1024:.0f} KB），单文件小游戏建议控制在 200 KB 以内")
    elif size > 200 * 1024:
        warnings.append(f"文件较大（{size / 1024:.0f} KB），可考虑压缩内联资源")
    if p.suffix.lower() not in (".html", ".htm"):
        warnings.append("文件扩展名不是 .html，浏览器可能不会按网页打开")

    result["ok"] = len(errors) == 0
    return result


# --------------------------------------------------------------------------- CLI
def _print_report(report: dict) -> None:
    status = "PASS" if report["ok"] else "FAIL"
    stats = report["stats"]
    print(
        f"[{status}] {report['path']}  "
        f"({stats['bytes'] / 1024:.1f} KB, {stats['lines']} 行, {stats['scripts']} 段脚本)"
    )
    for w in report["warnings"]:
        print(f"  ! 提示：{w}")
    for e in report["errors"]:
        print(f"  x 错误：{e}")


def cmd_list(_args: argparse.Namespace) -> int:
    print(f"game-forge 内置 {len(TEMPLATES)} 套单文件游戏模板：\n")
    for tid, meta in TEMPLATES.items():
        print(f"  {tid:<10} {meta['title']}  [{', '.join(meta['tags'])}]")
        print(f"  {'':<10} {meta['tagline']}")
    print("\n用法示例：")
    print("  python gamegen.py new breakout --out my-game --title \"我的打砖块\"")
    print("  python gamegen.py gallery --out playable")
    return 0


def cmd_new(args: argparse.Namespace) -> int:
    try:
        target = new_game(args.template, args.out, title=args.title, force=args.force)
    except GameForgeError as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 1
    print(f"已生成：{target}")
    report = validate_html(target)
    _print_report(report)
    if report["ok"]:
        print(f"下一步：用浏览器打开 {target}，或用 `python -m http.server` 在本机预览。")
    return 0 if report["ok"] else 1


def cmd_gallery(args: argparse.Namespace) -> int:
    try:
        index, pages = gallery(args.out, force=args.force)
    except GameForgeError as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 1
    print(f"合集入口：{index}")
    ok = True
    for page in pages:
        report = validate_html(page)
        _print_report(report)
        ok = ok and report["ok"]
    return 0 if ok else 1


def cmd_validate(args: argparse.Namespace) -> int:
    reports = [validate_html(p) for p in args.paths]
    if args.json:
        payload = reports[0] if len(reports) == 1 else reports
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        for report in reports:
            _print_report(report)
    return 0 if all(r["ok"] for r in reports) else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="gamegen",
        description="game-forge：生成并校验可直接游玩的单文件 HTML5 小游戏。",
    )
    parser.add_argument("--version", action="version", version=f"game-forge {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_list = sub.add_parser("list", help="列出内置游戏模板")
    p_list.set_defaults(func=cmd_list)

    p_new = sub.add_parser("new", help="用模板生成一个新游戏")
    p_new.add_argument("template", help="模板 id（见 list）")
    p_new.add_argument("--out", required=True, help="输出文件夹")
    p_new.add_argument("--title", help="游戏标题（默认使用模板标题）")
    p_new.add_argument("--force", action="store_true", help="覆盖已存在的 index.html")
    p_new.set_defaults(func=cmd_new)

    p_gal = sub.add_parser("gallery", help="生成包含全部模板的可浏览合集")
    p_gal.add_argument("--out", required=True, help="合集输出文件夹")
    p_gal.add_argument("--force", action="store_true", help="覆盖已存在的合集文件")
    p_gal.set_defaults(func=cmd_gallery)

    p_val = sub.add_parser("validate", help="校验 HTML 游戏文件（可传多个）")
    p_val.add_argument("paths", nargs="+", help="HTML 文件或包含 index.html 的文件夹")
    p_val.add_argument("--json", action="store_true", help="输出 JSON 报告")
    p_val.set_defaults(func=cmd_validate)

    return parser


def main(argv: Optional[list[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())