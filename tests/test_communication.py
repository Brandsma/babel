"""Tests for communication channel."""

import pytest
from babel.communication.channel import (
    CommunicationChannel,
    ConversationLog,
    Exchange,
    MessageType,
)


class TestCommunicationChannel:
    def test_create_channel(self):
        channel = CommunicationChannel(maze_id=1, max_exchanges=50)
        assert channel.max_exchanges == 50
        assert channel.remaining == 50
        assert not channel.is_exhausted

    def test_send_message(self):
        channel = CommunicationChannel(maze_id=1)
        exchange = channel.send(
            sender="Observer",
            receiver="Navigator",
            content="The exit is near the Red Tree",
            message_type=MessageType.OBSERVATION,
        )
        assert exchange.turn == 1
        assert exchange.sender == "Observer"
        assert exchange.receiver == "Navigator"
        assert exchange.message_type == MessageType.OBSERVATION

    def test_turn_increments(self):
        channel = CommunicationChannel(maze_id=1)
        channel.send("A", "B", "msg1")
        channel.send("B", "A", "msg2")
        assert channel.log.total_exchanges == 2

    def test_is_exhausted(self):
        channel = CommunicationChannel(maze_id=1, max_exchanges=2)
        channel.send("A", "B", "msg1")
        channel.send("B", "A", "msg2")
        assert channel.is_exhausted
        assert channel.remaining == 0

    def test_log_tracks_exchanges(self):
        channel = CommunicationChannel(maze_id=1, max_exchanges=10)
        channel.send("O", "N", "Look around")
        channel.send("N", "O", "I see a wall to the north")
        assert len(channel.log.exchanges) == 2


class TestExchange:
    def test_exchange_has_timestamp(self):
        exchange = Exchange(
            turn=1, sender="O", receiver="N",
            message_type=MessageType.INSTRUCTION, content="Go north"
        )
        assert exchange.timestamp is not None
        assert "T" in exchange.timestamp  # ISO format

    def test_exchange_to_dict(self):
        exchange = Exchange(
            turn=1, sender="O", receiver="N",
            message_type=MessageType.INSTRUCTION, content="Go north",
            metadata={"direction": "N"},
        )
        d = exchange.to_dict()
        assert d["turn"] == 1
        assert d["sender"] == "O"
        assert d["content"] == "Go north"


class TestConversationLog:
    def test_total_tokens_approximation(self):
        log = ConversationLog(maze_id=1)
        log.add(Exchange(1, "O", "N", MessageType.OBSERVATION, "The exit is near"))
        log.add(Exchange(2, "N", "O", MessageType.MOVEMENT, "MOVE N"))
        assert log.total_tokens >= 4  # ~4 words

    def test_to_dict_includes_maze_id(self):
        log = ConversationLog(maze_id=42)
        d = log.to_dict()
        assert d["maze_id"] == 42