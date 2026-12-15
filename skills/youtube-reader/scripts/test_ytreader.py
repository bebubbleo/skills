#!/usr/bin/env python3
"""Offline tests for ytreader normalization, no network."""

import unittest

import ytreader

FIXTURE = {
    "id": "jNQXAC9IVRw",
    "title": "Me at the zoo",
    "webpage_url": "https://www.youtube.com/watch?v=jNQXAC9IVRw",
    "duration": 19,
    "upload_date": "20050424",
    "description": "The first video on YouTube",
    "view_count": 100,
    "like_count": 10,
    "comment_count": 5,
    "channel": "jawed",
    "channel_id": "UC4QobU6STFB0P71PMvOGN5A",
    "channel_url": "https://www.youtube.com/channel/UC4QobU6STFB0P71PMvOGN5A",
    "channel_follower_count": 6760000,
    "comments": [
        {"author": "@a", "text": "first", "like_count": 3, "is_pinned": True}
    ],
}


class NormalizeTest(unittest.TestCase):
    def test_without_comments(self):
        r = ytreader.normalize(FIXTURE, comments=0)
        self.assertEqual(r["metrics"]["views"], 100)
        self.assertEqual(r["channel"]["followers"], 6760000)
        self.assertNotIn("comments", r)

    def test_with_comments(self):
        r = ytreader.normalize(FIXTURE, comments=5)
        self.assertEqual(r["comments"][0]["author"], "@a")
        self.assertIn("Me at the zoo", ytreader.format_result(r))


if __name__ == "__main__":
    unittest.main()
