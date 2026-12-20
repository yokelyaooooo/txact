<p align="center">
  <img src="docs/assets/hero-banner.svg" alt="TxAct — Git for Agent Execution" width="100%" />
</p>

<p align="center">
  <a href="README.md">English</a> | <b>中文文档</b>
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache--2.0-blue.svg" alt="License: Apache-2.0" /></a>
  <img src="https://img.shields.io/badge/python-3.10%2B-3776AB.svg" alt="Python 3.10+" />
  <img src="https://img.shields.io/badge/dependencies-zero%20runtime-10b981.svg" alt="Zero Dependencies" />
  <img src="https://img.shields.io/badge/tests-10%2F10%20passing-10b981.svg" alt="Tests Passing" />
</p>

**TxAct**（*Transactional Speculative Execution Runtime*）用 **MVCC 因果事务图** 替代传统的线性不可逆 `ReAct` 循环：在隔离的 Copy-on-Write 快照中并发推测分支，通过三层确定性契约门禁拦截错误与密钥泄露，确保失败分支绝不污染 Prefix Cache，并自动导出零标注 `(chosen, rejected)` 对比样本供本地 LoRA / DPO 蒸馏微调。

---

## 演示动画（分支竞速 · 门禁回滚 · DPO 导出）

<p align="center">
  <img src="docs/assets/txact-demo.gif" alt="TxAct 终端 DAG 动态演示" width="96%" />
</p>

<sub>高清短视频版本：<a href="docs/assets/txact-demo.mp4"><code>docs/assets/txact-demo.mp4</code></a></sub>

---

## 10 秒零依赖快速上手

```bash
git clone https://github.com/yokelyaooooo/txact.git
cd txact

# 1. 运行 3 分支推测修复演示（完全离线，无需 GPU 或 API Key）
python3 -m txact demo

# 2. 启动零依赖 curses 交互式终端界面（CI / 非 TTY 加 --headless）
python3 -m txact tui

# 3. 启动本地 Web GUI（深浅色 SVG DAG 可视化 + REST/SSE API）
python3 -m txact gui --port 8765

# 4. 复现 TxBench 基准测试并导出 DPO JSONL 训练数据
python3 -m txact bench --iterations 5
python3 -m txact export-dpo --out txact_dpo_traces.jsonl
```

运行全部单元测试与集成测试：

```bash
python3 -m unittest discover -s tests -v
```

---

## 系统架构

<p align="center">
  <img src="docs/assets/architecture.svg" alt="TxAct 系统架构图" width="100%" />
</p>

---

## TxBench 实测对比

<p align="center">
  <img src="docs/assets/benchmark.png" alt="TxBench 对比图表" width="96%" />
</p>

| 运行模式 | 通过率（5 轮） | Prefix Cache 命中率 | 幻觉逃逸率 (HER) | 导出对比样本 |
| --- | :---: | :---: | :---: | :---: |
| Linear ReAct (单分支) | 0 / 5 | 63.75% | 100.0% | 0 |
| **TxAct v0.3 (3 分支 CoW)** | **5 / 5** | **93.75%** | **0.0%** | **10** |

---

## 与主流 Agent 框架的差异

| 维度 | Codex CLI / OpenCode | Orca ADE | Claude Code | **TxAct** |
| --- | --- | --- | --- | --- |
| 执行抽象 | 线性循环 + `/undo` | 多 Git Worktree 并发 | 线性循环 + Subagent | **MVCC 因果事务图** |
| 回滚机制 | 事后手动撤销 | 人工对比 Diff 丢弃 | 上下文重述恢复 | **门禁驱动 `O(1)` 原子中止** |
| 缓存卫生 | 单会话前缀缓存 | 多独立会话分别计费 | 显式断点标记 | **仅已提交增量进入前缀** |
| 异构路由 | 手动选单模型 | 手动扇出多 CLI | 单厂商模型族 | **本地 GPU 试探 → 校验升级云端** |
| 自进化闭环 | 无内置蒸馏 | 无偏好样本导出 | 自动记忆笔记 | **自动导出 DPO/LoRA JSONL** |

---

## 开源路线图

- [x] **v0.1** — 最小 MVCC 因果图、契约门禁与对比轨迹导出
- [x] **v0.2** — 3-way 合并、Git Worktree 适配、三层门禁、MCP 插件、TUI/GUI 与 TxBench
- [x] **v0.3** — 高颜值视觉资产（头图、架构 SVG、TxBench 图、GIF & MP4 演示）与双语 README
- [ ] **v0.4** — 真实 Git Worktree 并发执行器 + `4×RTX 4090` 一键 LoRA 夜间蒸馏脚本
- [ ] **v0.5** — 对接 OpenCode / Claude Code / Codex CLI 的 MCP 桥接插件与公开排行榜

欢迎阅读 [CONTRIBUTING.md](CONTRIBUTING.md) 与 [SECURITY.md](SECURITY.md)，本项目采用 [Apache-2.0](LICENSE) 许可。
