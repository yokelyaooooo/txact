"""Zero-dependency HTTP REST + SSE backend for TxAct v0.2 Web GUI."""

from __future__ import annotations

import json
import threading
import time
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, List

from ..core import BackendConfig, ModelTier
from ..demo_scenarios import create_demo_session

STATIC_INDEX = Path(__file__).parent / "static" / "index.html"


class GuiState:
    """Thread-safe in-memory state backing the local TxAct Web GUI."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.events: List[Dict[str, Any]] = []
        self.reset()

    def reset(self) -> Dict[str, Any]:
        with self._lock:
            self.task, self.runtime, self.contract, self.router, self.exporter = create_demo_session()
            self.events.append({"type": "reset", "ts": time.time(), "head_id": self.runtime.graph.head_id})
            return self._snapshot_unlocked()

    def _snapshot_unlocked(self) -> Dict[str, Any]:
        return {
            "task": self.task,
            "dag": self.runtime.graph.to_dag_payload(),
            "metrics": self.runtime.metrics.to_dict(),
            "router": self.router.stats(),
            "traces": self.exporter.to_records(),
            "head_files": self.runtime.graph.head.snapshot.files,
        }

    def snapshot(self) -> Dict[str, Any]:
        with self._lock:
            return self._snapshot_unlocked()

    def run_race(self, branches: int = 3) -> Dict[str, Any]:
        with self._lock:
            n = max(1, min(3, int(branches)))
            cands = self.router.propose_local(self.runtime.graph.head.snapshot, self.task, n=n)
            winner, evaluated = self.runtime.race_branches(cands, self.contract)
            pairs = self.exporter.harvest_race(self.task, winner, evaluated)
            self.events.append(
                {
                    "type": "race",
                    "ts": time.time(),
                    "winner": winner.node_id if winner else None,
                    "pairs_added": len(pairs),
                }
            )
            payload = self._snapshot_unlocked()
            payload["last_winner"] = winner.node_id if winner else None
            return payload

    def rollback(self, target_id: str | None = None) -> Dict[str, Any]:
        with self._lock:
            tid = target_id or self.runtime.graph.head.parent_id or "tx_root"
            self.runtime.graph.rollback_to(tid)
            self.runtime.metrics.rollback_events += 1
            self.events.append({"type": "rollback", "ts": time.time(), "head_id": tid})
            return self._snapshot_unlocked()

    def update_config(self, body: Dict[str, Any]) -> Dict[str, Any]:
        with self._lock:
            tier_str = body.get("tier", self.router.local_backend.config.tier.value)
            try:
                tier = ModelTier(tier_str)
            except ValueError:
                tier = self.router.local_backend.config.tier
            self.router.local_backend.config = BackendConfig(
                tier=tier,
                base_url=str(body.get("base_url", self.router.local_backend.config.base_url)),
                model=str(body.get("model", self.router.local_backend.config.model)),
                api_key_env=str(body.get("api_key_env", self.router.local_backend.config.api_key_env)),
            )
            self.events.append({"type": "config", "ts": time.time(), "tier": tier.value})
            return self._snapshot_unlocked()


def _make_handler(state: GuiState):
    class TxActHandler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
            return

        def _send_json(self, code: int, payload: Dict[str, Any]) -> None:
            raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def _read_json(self) -> Dict[str, Any]:
            length = int(self.headers.get("Content-Length", "0") or 0)
            if length == 0:
                return {}
            return json.loads(self.rfile.read(length).decode("utf-8"))

        def do_GET(self) -> None:  # noqa: N802
            if self.path in ("/", "/index.html"):
                html = STATIC_INDEX.read_bytes()
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(html)))
                self.end_headers()
                self.wfile.write(html)
                return
            if self.path == "/api/state":
                self._send_json(HTTPStatus.OK, state.snapshot())
                return
            if self.path == "/api/events":
                # Single-flush SSE snapshot to stay responsive without blocking worker threads
                snap = state.snapshot()
                data = f"data: {json.dumps(snap, ensure_ascii=False)}\n\n".encode("utf-8")
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "text/event-stream")
                self.send_header("Cache-Control", "no-cache")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
                return
            if self.path == "/api/export-dpo":
                jsonl = "\n".join(json.dumps(r, ensure_ascii=False) for r in state.snapshot()["traces"])
                raw = (jsonl + ("\n" if jsonl else "")).encode("utf-8")
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "application/x-ndjson; charset=utf-8")
                self.send_header("Content-Disposition", 'attachment; filename="txact_dpo_traces.jsonl"')
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
                return
            self._send_json(HTTPStatus.NOT_FOUND, {"error": "not_found"})

        def do_POST(self) -> None:  # noqa: N802
            try:
                body = self._read_json()
            except Exception as exc:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": f"invalid json: {exc}"})
                return

            if self.path == "/api/run":
                self._send_json(HTTPStatus.OK, state.run_race(branches=body.get("branches", 3)))
                return
            if self.path == "/api/rollback":
                try:
                    self._send_json(HTTPStatus.OK, state.rollback(body.get("target_id")))
                except KeyError as exc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                return
            if self.path == "/api/reset":
                self._send_json(HTTPStatus.OK, state.reset())
                return
            if self.path == "/api/config":
                self._send_json(HTTPStatus.OK, state.update_config(body))
                return
            self._send_json(HTTPStatus.NOT_FOUND, {"error": "not_found"})

    return TxActHandler


def create_server(host: str = "127.0.0.1", port: int = 8765) -> ThreadingHTTPServer:
    state = GuiState()
    server = ThreadingHTTPServer((host, port), _make_handler(state))
    server.txact_state = state  # type: ignore[attr-defined]
    return server


def serve_gui(host: str = "127.0.0.1", port: int = 8765) -> None:
    server = create_server(host, port)
    print(f"TxAct v0.2 Web GUI running at http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
