"""Communication channel for Babel experiments.

Records all exchanges between agents with structured logging
for post-hoc interpretability analysis.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path


class MessageType:
    OBSERVATION = "observation"
    INSTRUCTION = "instruction"
    QUESTION = "question"
    MOVEMENT = "movement"
    STATUS = "status"


@dataclass
class Exchange:
    """A single communication exchange between agents."""
    turn: int
    sender: str
    receiver: str
    message_type: str
    content: str
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    metadata: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "turn": self.turn,
            "sender": self.sender,
            "receiver": self.receiver,
            "message_type": self.message_type,
            "content": self.content,
            "timestamp": self.timestamp,
            "metadata": self.metadata,
        }


@dataclass
class ConversationLog:
    """Complete log of all exchanges in a maze simulation."""
    maze_id: int
    exchanges: list[Exchange] = field(default_factory=list)
    maze_config: dict = field(default_factory=dict)

    def add(self, exchange: Exchange) -> None:
        self.exchanges.append(exchange)

    @property
    def total_exchanges(self) -> int:
        return len(self.exchanges)

    @property
    def total_tokens(self) -> int:
        """Approximate token count (very rough)."""
        return sum(len(e.content.split()) for e in self.exchanges)

    def to_dict(self) -> dict:
        return {
            "maze_id": self.maze_id,
            "maze_config": self.maze_config,
            "total_exchanges": self.total_exchanges,
            "total_tokens": self.total_tokens,
            "exchanges": [e.to_dict() for e in self.exchanges],
        }

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.to_dict(), indent=2))


class CommunicationChannel:
    """Turn-based communication channel between agents."""

    def __init__(self, maze_id: int, max_exchanges: int = 50):
        self.log = ConversationLog(maze_id=maze_id)
        self.max_exchanges = max_exchanges
        self._current_turn = 0

    @property
    def is_exhausted(self) -> bool:
        return self._current_turn >= self.max_exchanges

    @property
    def remaining(self) -> int:
        return self.max_exchanges - self._current_turn

    def send(
        self,
        sender: str,
        receiver: str,
        content: str,
        message_type: str = MessageType.INSTRUCTION,
        **metadata,
    ) -> Exchange:
        """Send a message through the channel."""
        self._current_turn += 1
        exchange = Exchange(
            turn=self._current_turn,
            sender=sender,
            receiver=receiver,
            message_type=message_type,
            content=content,
            metadata=metadata,
        )
        self.log.add(exchange)
        return exchange

    def save_log(self, path: Path) -> None:
        self.log.save(path)