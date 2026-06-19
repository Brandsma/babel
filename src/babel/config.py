"""Configuration loader for Babel."""

import os
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class BabelConfig:
    """Central configuration for Babel experiments."""

    # API configuration
    anthropic_api_key: str = field(default_factory=lambda: os.environ.get("ANTHROPIC_API_KEY", ""))
    openai_api_key: str = field(default_factory=lambda: os.environ.get("OPENAI_API_KEY", ""))
    model: str = "claude-sonnet-4-20250514"

    # Maze defaults
    default_maze_size: int = 8
    min_landmarks: int = 3
    max_landmarks: int = 6

    # Simulation
    default_max_turns: int = 50
    default_num_mazes: int = 5

    # Phase 2 pressure settings
    max_message_length: int = 280
    max_exchanges: int = 20

    # Paths
    results_dir: str = str(Path(__file__).parent.parent.parent / "results")
    log_dir: str = str(Path(__file__).parent.parent.parent / "logs")

    @property
    def has_llm_access(self) -> bool:
        return bool(self.anthropic_api_key) or bool(self.openai_api_key)


_config: BabelConfig | None = None


def get_config() -> BabelConfig:
    global _config
    if _config is None:
        _config = BabelConfig()
    return _config