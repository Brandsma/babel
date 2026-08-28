"""Tests for the language metrics."""

from babel.communication.analysis import (
    avg_message_length,
    content_tokens,
    language_summary,
    name_reports,
    object_token_counts,
)
from babel.communication.channel import ConversationLog, Exchange


def make_log():
    log = ConversationLog(maze_id=1)
    log.add(
        Exchange(
            1, "Observer", "Navigator", "instruction",
            "Go to the blorp", metadata={"target_id": 0},
        )
    )
    log.add(
        Exchange(
            2, "Navigator", "Observer", "movement",
            "The blorp hums", metadata={"on_id": 0, "visible_ids": [0], "hum": True},
        )
    )
    log.add(
        Exchange(
            3, "Observer", "Navigator", "instruction",
            "Go to the zim", metadata={"target_id": 1},
        )
    )
    return log


class TestContentTokens:
    def test_drops_bitmaps(self):
        assert content_tokens("█···█\n·███· blorp") == ["blorp"]

    def test_drops_single_letters_and_function_words(self):
        assert content_tokens("Go N to the zim.") == ["zim"]

    def test_strips_punctuation(self):
        assert content_tokens("The 'blorp', again!") == ["blorp"]

    def test_strips_markdown_emphasis(self):
        # Agents write invented names as **Name**; the asterisks must not
        # hide the name from the metric
        assert content_tokens("Move toward the **Spire** and `blorp`") == ["spire", "blorp"]


class TestObjectTokenCounts:
    def test_counts_follow_metadata(self):
        counts = object_token_counts(make_log())
        assert counts[0]["blorp"] == 2
        assert counts[1]["zim"] == 1
        assert "zim" not in counts[0]

    def test_exchanges_without_ids_are_skipped(self):
        log = ConversationLog(maze_id=1)
        log.add(Exchange(1, "A", "B", "status", "blorp blorp"))
        assert object_token_counts(log) == {}


class TestNameReports:
    def test_distinctive_names(self):
        reports = name_reports(object_token_counts(make_log()))
        by_id = {r.object_id: r for r in reports}
        assert by_id[0].top_token == "blorp"
        assert by_id[0].distinctive
        assert by_id[1].top_token == "zim"
        assert by_id[1].distinctive

    def test_shared_top_token_is_not_distinctive(self):
        from collections import Counter

        counts = {0: Counter({"thing": 3}), 1: Counter({"thing": 2})}
        reports = name_reports(counts)
        assert not any(r.distinctive for r in reports)


class TestSummary:
    def test_avg_message_length(self):
        assert avg_message_length(make_log()) == (4 + 3 + 4) / 3

    def test_language_summary_shape(self):
        summary = language_summary([make_log()])
        assert summary["vocabulary_size"] == 3  # blorp, hums, zim
        assert len(summary["avg_message_length_by_episode"]) == 1
        assert len(summary["name_reports"]) == 2
