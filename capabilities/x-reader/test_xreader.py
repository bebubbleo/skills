#!/usr/bin/env python3
"""Offline tests for xreader: parsing and normalization, no network."""

import unittest

import xreader


class ParseTest(unittest.TestCase):
    def test_status_id_from_url(self):
        self.assertEqual(
            xreader.parse_status_id("https://x.com/jack/status/20"), "20"
        )
        self.assertEqual(
            xreader.parse_status_id("https://twitter.com/a/status/123456789?s=20"),
            "123456789",
        )

    def test_status_id_bare(self):
        self.assertEqual(xreader.parse_status_id("123456789"), "123456789")

    def test_status_id_invalid(self):
        with self.assertRaises(ValueError):
            xreader.parse_status_id("https://example.com/nope")

    def test_article_link_asks_for_status_link(self):
        with self.assertRaisesRegex(ValueError, "Article"):
            xreader.parse_status_id("https://x.com/i/article/2125597913397248000")

    def test_handle(self):
        self.assertEqual(xreader.parse_handle("@elonmusk"), "elonmusk")
        self.assertEqual(xreader.parse_handle("https://x.com/jack"), "jack")
        with self.assertRaises(ValueError):
            xreader.parse_handle("not a handle!")


class NormalizeTest(unittest.TestCase):
    def test_normalize_status(self):
        raw = {
            "id": "20",
            "url": "https://x.com/jack/status/20",
            "text": "just setting up my twttr",
            "author": {"screen_name": "jack", "name": "jack"},
            "likes": 1,
            "retweets": 2,
            "replies": 3,
            "views": 4,
            "media": {"photos": [{"url": "https://pbs.twimg.com/a.jpg"}], "videos": []},
        }
        s = xreader.normalize_status(raw)
        self.assertEqual(s["author"], "jack")
        self.assertEqual(s["reposts"], 2)
        self.assertEqual(s["photos"], ["https://pbs.twimg.com/a.jpg"])
        self.assertIn("just setting up", xreader.format_status(s))

    def test_extract_article_keeps_structure(self):
        raw = {
            "article": {
                "id": "1",
                "title": "T",
                "preview_text": "p",
                "content": {
                    "blocks": [
                        {"type": "unstyled", "text": "intro"},
                        {"type": "header-two", "text": "Section"},
                        {"type": "unordered-list-item", "text": "item"},
                        {"type": "atomic", "text": " "},
                    ]
                },
                "media_entities": [
                    {"media_info": {"original_img_url": "https://pbs.twimg.com/x.jpg"}}
                ],
            }
        }
        a = xreader.extract_article(raw)
        self.assertEqual(a["text"], "intro\n\n## Section\n\n- item")
        self.assertEqual(a["media"], ["https://pbs.twimg.com/x.jpg"])


if __name__ == "__main__":
    unittest.main()
