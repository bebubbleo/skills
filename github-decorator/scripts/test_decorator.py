import tempfile
import unittest
from pathlib import Path

from make_banner import make_banner
from readme_audit import audit


class TestBanner(unittest.TestCase):
    def test_escapes_and_contains(self):
        svg = make_banner("a<b", "tag & line", "#000", "#111", "#f97316")
        self.assertIn("a&lt;b", svg)
        self.assertIn("tag &amp; line", svg)
        self.assertTrue(svg.startswith("<svg"))


class TestAudit(unittest.TestCase):
    def test_full_readme_scores_high_and_finds_broken(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "README.md"
            p.write_text(
                "![banner](assets/banner.svg)\n"
                "![stars](https://img.shields.io/github/stars/a/b)\n"
                "# demo\n\n一句话定位写在这里足够长。\n\n"
                "[English](README.en.md)\n\n## 功能\n- x\n\n"
                "## 快速开始\n```bash\npip install demo\n```\n\n"
                "## 使用\n运行 demo。\n\n## 许可证\nMIT\n",
                encoding="utf-8")
            report = audit(p)
            present = {c["id"] for c in report["checks"] if c["present"]}
            self.assertTrue({"banner", "badges", "features", "quickstart",
                             "code_block", "license", "multilingual"} <= present)
            self.assertIn("assets/banner.svg", report["broken_links"])
            self.assertIn("README.en.md", report["broken_links"])


if __name__ == "__main__":
    unittest.main()
