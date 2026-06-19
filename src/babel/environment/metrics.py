"""Metrics for evaluating Babel experiments."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class SimulationResult:
    """Result of a single maze simulation."""
    maze_id: int
    success: bool
    steps: int
    tokens_used: int
    exchanges: int
    max_exchanges_allowed: int
    maze_size: int
    
    # Optional metadata
    error_message: str | None = None
    trajectory: list[str] = field(default_factory=list)


@dataclass
class ExperimentSummary:
    """Summary across multiple maze runs."""
    total_mazes: int
    successful: int
    failed: int
    avg_steps: float
    avg_tokens: float
    avg_exchanges: float
    success_rate: float
    results: list[SimulationResult] = field(default_factory=list)

    @classmethod
    def from_results(cls, results: list[SimulationResult]) -> ExperimentSummary:
        successes = [r for r in results if r.success]
        failures = [r for r in results if not r.success]
        return cls(
            total_mazes=len(results),
            successful=len(successes),
            failed=len(failures),
            avg_steps=sum(r.steps for r in successes) / len(successes) if successes else 0.0,
            avg_tokens=sum(r.tokens_used for r in results) / len(results) if results else 0.0,
            avg_exchanges=sum(r.exchanges for r in results) / len(results) if results else 0.0,
            success_rate=len(successes) / len(results) if results else 0.0,
            results=results,
        )