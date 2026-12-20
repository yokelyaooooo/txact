"""Core engine exports for TxAct v0.2."""

from .contracts import Contract, GateCheck, VerificationResult, build_three_tier_contract, check_policy_tier, check_syntax_tier
from .distill import ContrastivePair, TrajectoryExporter
from .graph import ActionSpec, BranchStatus, CausalGraph, TxNode
from .mcp import MCPRegistry, MCPTool, TxPlugin
from .router import BackendConfig, HybridRouter, MockBackend, ModelBackend, ModelTier, OpenAICompatBackend
from .runtime import ExecutionMetrics, TxRuntime
from .state import GitWorktreeAdapter, MergeResult, StateSnapshot

__all__ = [
    "ActionSpec",
    "BackendConfig",
    "BranchStatus",
    "CausalGraph",
    "Contract",
    "ContrastivePair",
    "ExecutionMetrics",
    "GateCheck",
    "GitWorktreeAdapter",
    "HybridRouter",
    "MCPRegistry",
    "MCPTool",
    "MergeResult",
    "MockBackend",
    "ModelBackend",
    "ModelTier",
    "OpenAICompatBackend",
    "StateSnapshot",
    "TrajectoryExporter",
    "TxNode",
    "TxPlugin",
    "TxRuntime",
    "VerificationResult",
    "build_three_tier_contract",
    "check_policy_tier",
    "check_syntax_tier",
]
