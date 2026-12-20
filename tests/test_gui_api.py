"""Live HTTP integration tests for TxAct v0.2 Web GUI REST/SSE server."""

from __future__ import annotations

import json
import threading
import unittest
import urllib.request

from txact.gui.server import create_server


class TestGuiApi(unittest.TestCase):
    def setUp(self) -> None:
        self.server = create_server(host="127.0.0.1", port=0)
        self.port = self.server.server_address[1]
        self.base = f"http://127.0.0.1:{self.port}"
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()

    def _get(self, path: str) -> tuple[int, str]:
        with urllib.request.urlopen(self.base + path, timeout=5) as resp:
            return resp.status, resp.read().decode("utf-8")

    def _post(self, path: str, payload: dict) -> tuple[int, dict]:
        req = urllib.request.Request(
            self.base + path,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))

    def test_gui_html_and_full_api_lifecycle(self) -> None:
        status, html = self._get("/")
        self.assertEqual(status, 200)
        self.assertIn("TxAct v0.2", html)

        status, raw = self._get("/api/state")
        self.assertEqual(status, 200)
        st = json.loads(raw)
        self.assertEqual(st["dag"]["head_id"], "tx_root")

        status, run_res = self._post("/api/run", {"branches": 3})
        self.assertEqual(status, 200)
        self.assertIsNotNone(run_res["last_winner"])
        self.assertEqual(len(run_res["traces"]), 2)

        status, sse = self._get("/api/events")
        self.assertEqual(status, 200)
        self.assertTrue(sse.startswith("data: "))

        status, dpo = self._get("/api/export-dpo")
        self.assertEqual(status, 200)
        self.assertEqual(len(dpo.strip().splitlines()), 2)

        status, cfg_res = self._post("/api/config", {"tier": "local_vllm_4x4090", "model": "deepseek-r1-32b"})
        self.assertEqual(status, 200)
        self.assertEqual(cfg_res["router"]["local_backend"]["tier"], "local_vllm_4x4090")

        status, rb_res = self._post("/api/rollback", {"target_id": "tx_root"})
        self.assertEqual(status, 200)
        self.assertEqual(rb_res["dag"]["head_id"], "tx_root")

        status, rst_res = self._post("/api/reset", {})
        self.assertEqual(status, 200)
        self.assertEqual(len(rst_res["dag"]["nodes"]), 1)


if __name__ == "__main__":
    unittest.main()
