# SPDX-License-Identifier: Apache-2.0
"""Docker COPY closure and exact Python HTTP asset contract (no provider calls)."""
from html.parser import HTMLParser
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
import re
import shutil
import tempfile
import threading
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import urlopen
import app

ROOT = Path(__file__).resolve().parents[1]
ASSETS = {
    "szl-space-hologram.css": "text/css; charset=utf-8",
    "szl-space-hologram-base.css": "text/css; charset=utf-8",
    "szl-space-hologram.js": "application/javascript; charset=utf-8",
}


class Markup(HTMLParser):
    def __init__(self):
        super().__init__()
        self.local = set()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "link" and attrs.get("rel") == "stylesheet":
            val = attrs.get("href", "")
        elif tag == "script":
            val = attrs.get("src", "")
        else:
            return
        if val.startswith(("/", "./")):
            self.local.add(val.lstrip("./"))
        elif val and ":" not in val:
            self.local.add(val)


def get(base,path):
    try:
        with urlopen(base + path, timeout=5) as res:
            return res.status, res.headers, res.read()
    except HTTPError as res:
        with res:
            return res.code, res.headers, res.read()


class StaticAssets(unittest.TestCase):
    def setUp(self):
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = f"http://127.0.0.1:{self.server.server_port}"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()

    def test_source_static_paths_and_bytes(self):
        for file, mime in ASSETS.items():
            with self.subTest(file=file):
                status, headers, body = get(self.base, "/" + file)
                self.assertEqual(status, 200)
                self.assertEqual(headers["Content-Type"], mime)
                self.assertEqual(headers["X-Content-Type-Options"], "nosniff")
                self.assertEqual(body, (ROOT / file).read_bytes())

    def test_docker_copy_closure(self):
        lines = (ROOT / "Dockerfile").read_text().splitlines()
        copies = set()
        for line in lines:
            if line.startswith("COPY ") and line.endswith(" ./"):
                copies.update(line.split()[1:-1])
        with tempfile.TemporaryDirectory() as temp:
            staged = Path(temp)
            for file in copies:
                shutil.copyfile(ROOT / file, staged / file)
            with patch.object(app, "ROOT", staged):
                status, _, body = get(self.base, "/")
                self.assertEqual(status, 200)
                markup = Markup(); markup.feed(body.decode())
                self.assertLessEqual({"szl-space-hologram.css", "szl-space-hologram.js"}, markup.local)
                pending = list(markup.local)
                seen = set()
                while pending:
                    file = pending.pop()
                    if file in seen: continue
                    seen.add(file)
                    self.assertIn(file, copies)
                    status, headers, raw = get(self.base, "/" + file)
                    self.assertEqual(status, 200)
                    self.assertEqual(headers["Content-Type"], ASSETS[file])
                    self.assertEqual(raw, (ROOT / file).read_bytes())
                    if file.endswith(".css"):
                        pending.extend(re.findall(r'@import\s+url\(["\']?\./([^"\')]+)', raw.decode()))
                self.assertEqual(seen, set(ASSETS))

    def test_no_generic_file_server_and_missing_asset_is_unavailable(self):
        for path in ("/app.py", "/szl_re/underwrite.py", "/unknown.js", "/%2e%2e/app.py", "/szl-space-hologram.js/"):
            self.assertEqual(get(self.base, path)[0], 404)
        with tempfile.TemporaryDirectory() as temp:
            with patch.object(app, "ROOT", Path(temp)):
                status, _, body = get(self.base, "/szl-space-hologram.js")
                self.assertEqual(status, 503)
                self.assertEqual(json.loads(body)["error"], "STATIC_ASSET_UNAVAILABLE")

    def test_modeled_parcel_list_remains_unchanged(self):
        status, _, raw = get(self.base, "/api/parcels")
        self.assertEqual(status, 200)
        data=json.loads(raw)
        self.assertTrue(data["ok"])
        self.assertTrue(data["parcels"])
        for row in data["parcels"]:
            self.assertEqual(row["occupancy"], "UNAVAILABLE")
            self.assertEqual(row["honesty"], "MODELED")


if __name__ == "__main__":
    unittest.main()
