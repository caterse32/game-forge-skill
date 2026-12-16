import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import gamegen  # noqa: E402
from gamegen import (  # noqa: E402
    TEMPLATES,
    GameForgeError,
    gallery,
    new_game,
    render_template,
    validate_html,
)


class TemplateTests(unittest.TestCase):
    def test_four_templates_registered(self):
        self.assertEqual(list(TEMPLATES), ["breakout", "dodger", "snake", "memory"])
        for meta in TEMPLATES.values():
            self.assertTrue(meta["title"])
            self.assertTrue(meta["tagline"])
            self.assertGreaterEqual(len(meta["tags"]), 2)
            self.assertTrue((ROOT / "templates" / meta["file"]).is_file())

    def test_every_rendered_template_validates(self):
        with tempfile.TemporaryDirectory() as tmp:
            for tid, meta in TEMPLATES.items():
                text = render_template(tid, meta["title"])
                self.assertNotIn("{{", text)
                path = Path(tmp) / f"{tid}.html"
                path.write_text(text, encoding="utf-8")
                report = validate_html(path)
                self.assertTrue(report["ok"], f"{tid}: {report['errors']}")
                self.assertEqual(report["errors"], [])

    def test_custom_title_is_escaped(self):
        text = render_template("snake", "贪吃蛇 <A & B>")
        self.assertIn("<title>贪吃蛇 &lt;A &amp; B&gt;</title>", text)
        self.assertNotIn("<title>贪吃蛇 <A", text)

    def test_unknown_template_and_empty_title(self):
        with self.assertRaises(GameForgeError):
            render_template("pacman")
        with self.assertRaises(GameForgeError):
            render_template("snake", "   ")


class NewGameTests(unittest.TestCase):
    def test_new_game_creates_valid_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "my-game"
            target = new_game("breakout", out, title="我的打砖块")
            self.assertEqual(target, out / "index.html")
            self.assertTrue(target.is_file())
            self.assertIn("<title>我的打砖块</title>", target.read_text(encoding="utf-8"))
            self.assertTrue(validate_html(target)["ok"])

    def test_refuses_overwrite_without_force(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "game"
            new_game("memory", out, title="第一次")
            with self.assertRaises(GameForgeError):
                new_game("memory", out, title="第二次")
            self.assertIn("第一次", (out / "index.html").read_text(encoding="utf-8"))

            new_game("memory", out, title="第二次", force=True)
            self.assertIn("第二次", (out / "index.html").read_text(encoding="utf-8"))

    def test_output_path_is_a_file_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            blocker = Path(tmp) / "not-a-dir"
            blocker.write_text("x", encoding="utf-8")
            with self.assertRaises(GameForgeError):
                new_game("snake", blocker)


class GalleryTests(unittest.TestCase):
    def test_gallery_creates_hub_and_all_games(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "site"
            index, pages = gallery(out)
            self.assertEqual(index, out / "index.html")
            self.assertEqual(len(pages), 4)
            hub = index.read_text(encoding="utf-8")
            for tid in TEMPLATES:
                self.assertIn(f'href="{tid}/index.html"', hub)
                report = validate_html(out / tid / "index.html")
                self.assertTrue(report["ok"], f"{tid}: {report['errors']}")
            with self.assertRaises(GameForgeError):
                gallery(out)
            index2, _ = gallery(out, force=True)
            self.assertTrue(index2.is_file())


class ValidateTests(unittest.TestCase):
    def _write(self, tmp: str, text: str, name: str = "game.html") -> Path:
        path = Path(tmp) / name
        path.write_text(text, encoding="utf-8")
        return path

    def test_missing_file(self):
        report = validate_html("/nonexistent/game/index.html")
        self.assertFalse(report["ok"])
        self.assertIn("文件不存在", report["errors"][0])

    def test_rejects_unresolved_placeholder(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, render_template("dodger", "Demo").replace("<title>Demo</title>", "<title>{{TITLE}}</title>"))
            report = validate_html(path)
            self.assertFalse(report["ok"])
            self.assertTrue(any("占位符" in e for e in report["errors"]))

    def test_rejects_external_assets(self):
        with tempfile.TemporaryDirectory() as tmp:
            html = render_template("snake", "Demo")
            html = html.replace("</head>", '<script src="https://cdn.example.com/three.min.js"></script></head>')
            report = validate_html(self._write(tmp, html))
            self.assertFalse(report["ok"])
            self.assertTrue(any("外部" in e for e in report["errors"]))

    def test_rejects_missing_title_and_viewport(self):
        with tempfile.TemporaryDirectory() as tmp:
            html = render_template("memory", "Demo").replace("<title>Demo</title>", "<title></title>").replace('name="viewport"', 'name="robots"')
            report = validate_html(self._write(tmp, html))
            self.assertFalse(report["ok"])
            joined = "\n".join(report["errors"])
            self.assertIn("<title>", joined)
            self.assertIn("viewport", joined)

    def test_rejects_game_without_loop_or_restart(self):
        with tempfile.TemporaryDirectory() as tmp:
            html = "<!doctype html><html lang='zh'><head><meta name='viewport' content='width=device-width'><title>X</title></head><body><canvas id='c'></canvas><script>document.getElementById('c').addEventListener('click', ()=>{});</script></body></html>"
            report = validate_html(self._write(tmp, html))
            self.assertFalse(report["ok"])
            joined = "\n".join(report["errors"])
            self.assertIn("循环", joined)
            self.assertIn("重新开始", joined)

    def test_warns_on_non_html_extension(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, render_template("breakout", "Demo"), name="game.txt")
            report = validate_html(path)
            self.assertTrue(report["ok"])
            self.assertTrue(any(".html" in w for w in report["warnings"]))

    def test_validate_accepts_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            new_game("dodger", tmp)
            report = validate_html(tmp)
            self.assertTrue(report["ok"])


class CliTests(unittest.TestCase):
    def _run(self, *args):
        return subprocess.run(
            [sys.executable, str(ROOT / "gamegen.py"), *args],
            capture_output=True, text=True, cwd=str(ROOT),
        )

    def test_cli_list(self):
        proc = self._run("list")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("4 套", proc.stdout)
        for tid in TEMPLATES:
            self.assertIn(tid, proc.stdout)

    def test_cli_new_and_json_validate(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "demo"
            proc = self._run("new", "breakout", "--out", str(out), "--title", "CLI 打砖块")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("[PASS]", proc.stdout)
            self.assertTrue((out / "index.html").is_file())

            proc = self._run("validate", str(out / "index.html"), "--json")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            data = json.loads(proc.stdout)
            self.assertTrue(data["ok"])
            self.assertEqual(data["stats"]["scripts"], 1)

            again = self._run("new", "breakout", "--out", str(out))
            self.assertNotEqual(again.returncode, 0)

    def test_cli_validate_failure_exit_code(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.html"
            bad.write_text("<html><body>not a game</body></html>", encoding="utf-8")
            proc = self._run("validate", str(bad))
            self.assertEqual(proc.returncode, 1)
            self.assertIn("[FAIL]", proc.stdout)


if __name__ == "__main__":
    unittest.main()