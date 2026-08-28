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

    # Xenolab settings
    xeno_grid_size: int = 10
    xeno_num_objects: int = 10
    xeno_num_targets: int = 3
    xeno_num_blocked: int = 12
    xeno_episodes: int = 8
    xeno_max_turns: int = 60
    xeno_shape_size: int = 5
    xeno_min_shape_distance: int = 8

    # Local LLM (Ollama) settings
    llm_base_url: str = "http://localhost:11434"
    llm_model: str = "qwen3:30b-a3b-instruct-2507-q4_K_M"
    llm_num_ctx: int = 16384
    llm_max_reply_tokens: int = 160
    llm_briefing_tokens: int = 400
    llm_temperature: float = 0.7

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