#!/usr/bin/env python3
"""python3 run/test_run.py"""
import datetime as dt
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from unittest import mock

import state

CONFIG = state.read_json(state.CONFIG)


def utc(text):
    return dt.datetime.fromisoformat(text).replace(tzinfo=dt.timezone.utc)


def story(i):
    return {"id": f"2027-01-01-s{i}", "title": f"T{i}", "description": "d", "tags": ["story"]}


class StateTest(unittest.TestCase):
    def setUp(self):
        self.data = {"episodes": []}

    def post(self, i, now):
        out = state.claim(self.data, CONFIG, story(i), utc(now))
        state.done(self.data, story(i)["id"], f"v{i}")
        return out

    def slot(self, now):
        return state.plan(self.data, CONFIG, utc(now))["slot"]

    def test_midnight_and_lead_time(self):
        self.assertEqual(self.slot("2027-01-10T22:59:00"), "2027-01-11T13:00:00+01:00")  # 23:59 in Vienna
        self.assertEqual(self.slot("2027-01-10T23:01:00"), "2027-01-11T13:00:00+01:00")  # 00:01
        self.assertEqual(self.slot("2027-01-10T11:15:00"), "2027-01-10T13:00:00+01:00")  # exactly 45 min
        self.assertEqual(self.slot("2027-01-10T11:16:00"), "2027-01-10T19:00:00+01:00")

    def test_both_slots_taken_and_daily_limit(self):
        self.post(1, "2027-01-10T08:00:00")
        self.post(2, "2027-01-10T08:00:00")
        p = state.plan(self.data, CONFIG, utc("2027-01-10T08:00:00"))
        self.assertEqual((p["action"], p["slot"]), ("nothing", "2027-01-11T13:00:00+01:00"))
        with self.assertRaises(state.Bad):
            state.claim(self.data, CONFIG, story(3), utc("2027-01-10T08:00:00"))
        # 00:30 in Vienna is a new day
        self.assertEqual(state.plan(self.data, CONFIG, utc("2027-01-10T23:30:00"))["action"], "make")

    def test_summer_and_winter_time(self):
        for now, want in (("2027-03-27T19:00:00", "2027-03-28T13:00:00+02:00"),
                          ("2027-03-27T08:00:00", "2027-03-27T13:00:00+01:00"),
                          ("2027-10-30T19:00:00", "2027-10-31T13:00:00+01:00"),
                          ("2027-10-30T08:00:00", "2027-10-30T13:00:00+02:00"),
                          ("2027-03-28T10:15:00", "2027-03-28T13:00:00+02:00"),
                          ("2027-10-31T11:15:00", "2027-10-31T13:00:00+01:00")):
            self.assertEqual(self.slot(now), want, now)

    def test_review_then_auto_and_payload(self):
        for i in range(1, 4):
            now = utc(f"2027-01-1{i}T08:00:00")
            self.assertEqual(state.claim(self.data, CONFIG, story(i), now)["mode"], "review")
            p = state.payload(self.data, CONFIG, story(i), "https://x/y.mp4")
            self.assertNotIn("publish_at", p)
            self.assertEqual(p, {"account": "293165", "video_url": "https://x/y.mp4", "title": f"T{i}",
                                 "description": "d", "tags": ["story"], "category_id": "24",
                                 "made_for_kids": False, "privacy_status": "private"})
            state.done(self.data, story(i)["id"], "v")
        self.assertEqual(state.claim(self.data, CONFIG, story(4), utc("2027-01-14T08:00:00"))["mode"], "auto")
        p = state.payload(self.data, CONFIG, story(4), "https://x/y.mp4")
        self.assertEqual((p["publish_at"], p["privacy_status"]), ("2027-01-14T13:00:00+01:00", "private"))

    def test_double_claim_and_fail(self):
        now = utc("2027-01-10T08:00:00")
        state.claim(self.data, CONFIG, story(1), now)
        for i in (1, 2):
            with self.assertRaises(state.Bad):
                state.claim(self.data, CONFIG, story(i), now)
        self.assertEqual(state.plan(self.data, CONFIG, now)["action"], "resolve_claim")
        state.fail(self.data, story(1)["id"], "no")
        self.assertEqual(state.plan(self.data, CONFIG, now)["slot"], "2027-01-10T13:00:00+01:00")  # freed
        self.post(2, "2027-01-10T08:00:00")
        with self.assertRaises(state.Bad):
            state.claim(self.data, CONFIG, story(2), now)
        with self.assertRaises(state.Bad):
            state.fail(self.data, story(2)["id"], "no")
        with self.assertRaises(state.Bad):
            state.done(self.data, story(1)["id"], "v")

    def test_corrupt_file_is_left_alone(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "state.json")
            for bad in ("{broken", "[]", '{"episodes": [{"id": "a"}]}'):
                with open(path, "w") as f:
                    f.write(bad)
                with mock.patch.object(state, "STATE", path):
                    for argv in (["plan"], ["fail", "a", "r"]):
                        with self.assertRaises(SystemExit):
                            state.main(argv)
                with open(path) as f:
                    self.assertEqual(f.read(), bad)


class SaveTest(unittest.TestCase):
    """save.sh against a throwaway local origin."""

    def test_push_and_conflict(self):
        with tempfile.TemporaryDirectory() as d:
            def sh(*cmd, cwd=d, check=True):
                return subprocess.run(cmd, cwd=cwd, check=check, capture_output=True, text=True)

            def write(repo, name, text):
                with open(os.path.join(d, repo, name), "w") as f:
                    f.write(text)

            sh("git", "init", "-q", "--bare", "-b", "main", "origin.git")
            sh("git", "clone", "-q", "origin.git", "a")
            a = os.path.join(d, "a")
            os.makedirs(os.path.join(a, "run"))
            os.makedirs(os.path.join(a, "story"))
            shutil.copy(os.path.join(state.HERE, "save.sh"), os.path.join(a, "run"))
            write("a", "run/state.json", "0\n")
            write("a", "story/history.json", "0\n")
            write("a", "other", "0\n")
            sh("git", "checkout", "-q", "-B", "main", cwd=a)
            sh("git", "add", "-A", cwd=a)
            sh("git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "i", cwd=a)
            sh("git", "push", "-q", "origin", "main", cwd=a)
            sh("git", "clone", "-q", "origin.git", "b")
            write("a", "run/state.json", "1\n")
            write("a", "other", "dirty\n")
            sh("sh", "run/save.sh", "one", cwd=a)
            self.assertEqual(sh("git", "show", "main:run/state.json", cwd=d + "/origin.git").stdout, "1\n")
            self.assertEqual(sh("git", "show", "main:other", cwd=d + "/origin.git").stdout, "0\n")
            write("b", "run/state.json", "2\n")
            p = sh("sh", "run/save.sh", "two", cwd=d + "/b", check=False)
            self.assertNotEqual(p.returncode, 0)
            self.assertIn("conflict", p.stderr)
            self.assertEqual(sh("git", "show", "main:run/state.json", cwd=d + "/origin.git").stdout, "1\n")


if __name__ == "__main__":
    unittest.main()
