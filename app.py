#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""HF Space entry for szl-real-estate."""
from __future__ import annotations

import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from szl_re.underwrite import PARCELS, run_parcel
from szl_space_brain import anatomy, substrate_status

ROOT = Path(__file__).resolve().parent
STATIC_ASSETS = {
    "/szl-space-hologram.css": ("szl-space-hologram.css", "text/css; charset=utf-8"),
    "/szl-space-hologram-base.css": ("szl-space-hologram-base.css", "text/css; charset=utf-8"),
    "/szl-space-hologram.js": ("szl-space-hologram.js", "application/javascript; charset=utf-8"),
}


def _health_payload(brain: dict) -> dict:
    return {
        "ok": not brain["missing"],
        "occupancy": "UNAVAILABLE",
        "proven_trust": False,
        "second_brain": "LIVE" if not brain["missing"] else "DEGRADED",
        "locked_proven_count": brain["locked_proven_count"],
        "lambda": "Conjecture 1 OPEN",
    }


class Handler(BaseHTTPRequestHandler):
    server_version = "szl-real-estate/0.2"

    def log_message(self, fmt, *args):
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))

    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "content-type")

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors()
        self.end_headers()

    def _send(self, status, raw, ctype):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self._cors()
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        raw_path = urlparse(self.path).path
        if raw_path in STATIC_ASSETS:
            filename, mime = STATIC_ASSETS[raw_path]
            try:
                raw = (ROOT / filename).read_bytes()
            except OSError:
                self._send(503, json.dumps({"ok": False, "error": "STATIC_ASSET_UNAVAILABLE"}).encode(), "application/json")
                return
            self._send(200, raw, mime)
            return
        path = raw_path.rstrip("/") or "/"
        if path == "/healthz":
            # Liveness only: the process is serving. A degraded substrate is
            # reported in the body but must not get a serving process restarted.
            body = json.dumps(_health_payload(substrate_status())).encode()
            self._send(200, body, "application/json")
            return
        if path == "/readyz":
            # Readiness: fail the probe (503) while substrate imports are missing,
            # and name each missing module so the reason stays explicit.
            brain = substrate_status()
            payload = _health_payload(brain)
            payload["ready"] = not brain["missing"]
            payload["missing"] = [
                {"module": item["module"], "error": item["error"]} for item in brain["missing"]
            ]
            self._send(200 if payload["ready"] else 503, json.dumps(payload).encode(), "application/json")
            return
        if path == "/api/second-brain":
            self._send(200, json.dumps(anatomy("szl-real-estate"), indent=2).encode(), "application/json")
            return
        if path == "/api/formulas":
            self._send(200, json.dumps(substrate_status(), indent=2).encode(), "application/json")
            return
        if path == "/api/parcels":
            self._send(200, json.dumps({"ok": True, "parcels": list(PARCELS)}).encode(), "application/json")
            return
        if path in {"/", "/index.html"}:
            html = (ROOT / "index.html").read_text(encoding="utf-8")
            self._send(200, html.encode(), "text/html; charset=utf-8")
            return
        qs = parse_qs(urlparse(self.path).query, keep_blank_values=True)
        if path == "/api/underwrite":
            rec = run_parcel(qs.get("id", [""])[0], qs.get("signal", [""])[0])
            self._send(200 if rec["ok"] else 404, json.dumps(rec, indent=2, default=str).encode(), "application/json")
            return
        self._send(404, json.dumps({"ok": False}).encode(), "application/json")

    def do_POST(self):
        path = urlparse(self.path).path.rstrip("/") or "/"
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(max(0, min(length, 200000))) if length else b"{}"
        try:
            data = json.loads(raw.decode() or "{}")
        except json.JSONDecodeError:
            data = {}
        if path != "/api/underwrite":
            self._send(404, json.dumps({"ok": False}).encode(), "application/json")
            return
        if not isinstance(data, dict):
            self._send(400, json.dumps({"ok": False, "error": "request must be an object"}).encode(), "application/json")
            return
        rec = run_parcel(str(data.get("id") or ""), str(data.get("signal") or ""))
        self._send(200 if rec["ok"] else 404, json.dumps(rec, indent=2, default=str).encode(), "application/json")


if __name__ == "__main__":
    port = 7860
    print(f"[szl-real-estate] 0.0.0.0:{port} · second-brain governed runtime", file=sys.stderr)
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
