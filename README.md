<p align="center">
  <img src="docs/assets/hero-banner.svg" alt="TxAct — Git for Agent Execution" width="100%" />
</p>

<p align="center">
  <b>English</b> | <a href="README_ZH.md">中文文档</a>
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache--2.0-blue.svg" alt="License: Apache-2.0" /></a>
  <img src="https://img.shields.io/badge/python-3.10%2B-3776AB.svg" alt="Python 3.10+" />
  <img src="https://img.shields.io/badge/dependencies-zero%20runtime-10b981.svg" alt="Zero Dependencies" />
  <img src="https://img.shields.io/badge/tests-10%2F10%20passing-10b981.svg" alt="Tests Passing" />
</p>

**TxAct** (*Transactional Speculative Execution Runtime*) replaces linear, irreversible `ReAct` loops with an **MVCC Causal Transaction Graph** — branch speculatively in isolated Copy-on-Write snapshots, verify every mutation through deterministic 3-tier contracts, keep aborted context out of your prompt cache, and automatically export `(chosen, rejected)` pairs for local LoRA / DPO distillation.

> **Why developers star TxAct:** one syntax error or leaked secret in a linear agent loop poisons the context window and thrashes prefix caching. TxAct rolls failed branches back in `O(1)` pointer time with **0.0% hallucination escape** and **93.75% prefix cache hit rate**.

---

## Live Demo (Speculative Race · Rollback · DPO Export)

<p align="center">
  <img src="docs/assets/txact-demo.gif" alt="TxAct animated TUI/DAG demo" width="96%" />
</p>

<sub>High-resolution video version: <a href="docs/assets/txact-demo.mp4"><code>docs/assets/txact-demo.mp4</code></a></sub>

---

## 10-Second Zero-Dependency Quickstart

```bash
git clone https://github.com/yokelyaooooo/txact.git
cd txact

# 1. Run 3-branch speculative auth-fix demo (offline, no GPU or API key needed)
python3 -m txact demo

# 2. Launch interactive curses TUI (use --headless in CI / non-TTY)
python3 -m txact tui

# 3. Open local Web GUI (dark/light DAG visualizer, REST/SSE API, backend switcher)
python3 -m txact gui --port 8765

# 4. Reproduce TxBench comparison & export DPO JSONL traces
python3 -m txact bench --iterations 5
python3 -m txact export-dpo --out txact_dpo_traces.jsonl
```

Run the full test suite:

```bash
python3 -m unittest discover -s tests -v
```

---

## Architecture

<p align="center">
  <img src="docs/assets/architecture.svg" alt="TxAct Architecture Diagram" width="100%" />
</p>

| Module | Responsibility |
| --- | --- |
| `txact/core/state.py` | Immutable multi-file CoW `StateSnapshot`, deterministic `three_way_merge`, and `GitWorktreeAdapter` |
| `txact/core/graph.py` | Append-only MVCC `CausalGraph`, `O(1)` rollback, and clean prefix-cache projection |
| `txact/core/contracts.py` | 3-tier gate: Syntax/AST, Runtime/Tests, and Policy/Security + rollback cost model |
| `txact/core/router.py` | `HybridRouter` with OpenAI-compatible HTTP client (vLLM `4×RTX 4090`, Ollama, Cloud) + Offline Mock |
| `txact/core/mcp.py` | Reversible MCP tool & plugin registry (clean register/unload lifecycle) |
| `txact/core/distill.py` | Zero-label `(chosen, rejected)` contrastive JSONL exporter for DPO / SmartAD LoRA |
| `txact/tui.py` | Zero-dependency `curses` interactive TUI with automatic headless snapshot fallback |
| `txact/gui/` | `ThreadingHTTPServer` REST/SSE backend + dark/light SVG DAG web dashboard |

---

## TxBench Results

<p align="center">
  <img src="docs/assets/benchmark.png" alt="TxBench Comparison Chart" width="96%" />
</p>

| Mode | Passed (5 runs) | Prefix Cache Hit | Hallucination Escape Rate | Contrastive Pairs |
| --- | :---: | :---: | :---: | :---: |
| Linear ReAct (1-branch) | 0 / 5 | 63.75% | 100.0% | 0 |
| **TxAct v0.3 (3-branch CoW)** | **5 / 5** | **93.75%** | **0.0%** | **10** |

---

## How TxAct Compares

| Dimension | Codex CLI / OpenCode | Orca ADE | Claude Code | **TxAct** |
| --- | --- | --- | --- | --- |
| Execution Model | Linear loop + `/undo` | Parallel Git worktrees | Linear loop + subagents | **MVCC Causal Transaction Graph** |
| Rollback Semantics | Manual post-hoc undo | Manual diff discard | Prompt recovery | **Gate-triggered `O(1)` atomic abort** |
| Prompt Cache Hygiene | Single session prefix | Separate sessions | Explicit breakpoints | **Only committed Δ enters prefix** |
| Hybrid Model Routing | User-selected model | Manual fan-out | Single vendor family | **Local GPU speculative → cloud escalation** |
| Self-Evolution Loop | None built-in | None built-in | Auto memory notes | **Auto `(win, lose)` DPO/LoRA export** |

---

## Roadmap

- [x] **v0.1** — Minimal MVCC graph, deterministic contracts, contrastive JSONL export
- [x] **v0.2** — 3-way merge, Git Worktree adapter, 3-tier gates, MCP registry, TUI, REST/SSE GUI, TxBench
- [x] **v0.3** — Visual README assets (Hero, Architecture SVG, TxBench chart, GIF & MP4 demos)
- [ ] **v0.4** — Native Git Worktree execution runner + Unsloth/PEFT LoRA auto-distill script (`4×RTX 4090`)
- [ ] **v0.5** — MCP bridge plugins for OpenCode / Claude Code / Codex CLI & public `TxBench` leaderboard

## Contributing & Security

- Read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a PR.
- Report vulnerabilities privately per [SECURITY.md](SECURITY.md).
- Licensed under [Apache-2.0](LICENSE).

<sub>If TxAct saves your context window or local GPU budget, consider giving it a ⭐ on GitHub!</sub>
