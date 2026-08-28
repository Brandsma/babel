"""Language metrics over xenolab conversation logs.

The metrics work from the exchange metadata the runner records:
which object was the active target when the Observer spoke, and
which objects the Navigator could see when it spoke. The object ids
live only in that metadata; the agents never see them, so any
token-to-object association in the messages is the agents' own.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass

from babel.communication.channel import ConversationLog

# Function words and generic task words. Everything else counts as a
# content token that could carry an invented name.
STOPWORDS = frozenset(
    """
    a about again all also an and any are around as at back be been before
    below blocked but by can cannot come copy could did do does done down
    drawing each edge explore field find floor for found from get go going
    got had has have here how i if in is it its just keep know let like
    look looking looks make may me more move must my need new next no not
    now object objects of off on one only open or other our out over
    please reach reached right said same see seen should so some something
    stand step tell than that the their them then there these they think
    this three to touch touched toward towards try turn two under until up upon us very
    want was way we well went were what when where which will with would
    yes yet you your
    """.split()
)


def content_tokens(text: str) -> list[str]:
    """Lowercased word tokens with bitmaps, single letters, and function
    words removed."""
    tokens = []
    for raw in text.lower().split():
        word = raw.strip(".,:;!?()[]{}\"'*`_—-")
        if len(word) < 2 or not word.isalpha() or word in STOPWORDS:
            continue
        tokens.append(word)
    return tokens


def object_token_counts(log: ConversationLog) -> dict[int, Counter]:
    """Count content tokens against the object ids in play when each
    message was sent."""
    counts: dict[int, Counter] = defaultdict(Counter)
    for exchange in log.exchanges:
        meta = exchange.metadata
        ids: set[int] = set()
        if meta.get("target_id") is not None:
            ids.add(meta["target_id"])
        if meta.get("on_id") is not None:
            ids.add(meta["on_id"])
        ids.update(meta.get("visible_ids") or [])
        if not ids:
            continue
        tokens = content_tokens(exchange.content)
        for object_id in ids:
            counts[object_id].update(tokens)
    return dict(counts)


@dataclass
class NameReport:
    """The strongest token association for one object."""

    object_id: int
    top_token: str | None
    consistency: float  # share of the object's content tokens that are the top token
    distinctive: bool  # no other object has the same top token


def name_reports(counts: dict[int, Counter]) -> list[NameReport]:
    """The most-used token per object, and whether it is unique to it."""
    tops: dict[int, tuple[str | None, float]] = {}
    for object_id, counter in counts.items():
        if counter:
            token, n = counter.most_common(1)[0]
            tops[object_id] = (token, n / sum(counter.values()))
        else:
            tops[object_id] = (None, 0.0)
    reports = []
    for object_id, (token, consistency) in sorted(tops.items()):
        distinctive = token is not None and all(
            other_token != token
            for other_id, (other_token, _) in tops.items()
            if other_id != object_id
        )
        reports.append(NameReport(object_id, token, round(consistency, 3), distinctive))
    return reports


def consistency_trend(logs: list[ConversationLog]) -> list[float]:
    """Mean top-token consistency per episode, over the objects that had
    any content tokens that episode. A rising trend across episodes is
    the protocol stabilizing."""
    trend = []
    for log in logs:
        reports = [r for r in name_reports(object_token_counts(log)) if r.top_token]
        if reports:
            trend.append(round(sum(r.consistency for r in reports) / len(reports), 3))
        else:
            trend.append(0.0)
    return trend


def avg_message_length(log: ConversationLog) -> float:
    """Mean words per message, bitmap lines included."""
    if not log.exchanges:
        return 0.0
    return sum(len(e.content.split()) for e in log.exchanges) / len(log.exchanges)


def language_summary(logs: list[ConversationLog]) -> dict:
    """Cross-episode metrics: vocabulary size, message length per episode,
    and per-object name candidates.

    A falling message length with a rising, distinctive name consistency
    is the signature of a lexicon forming.
    """
    vocabulary: Counter = Counter()
    merged: dict[int, Counter] = defaultdict(Counter)
    lengths = []
    for log in logs:
        lengths.append(round(avg_message_length(log), 1))
        for exchange in log.exchanges:
            vocabulary.update(content_tokens(exchange.content))
        for object_id, counter in object_token_counts(log).items():
            merged[object_id].update(counter)
    return {
        "vocabulary_size": len(vocabulary),
        "avg_message_length_by_episode": lengths,
        "consistency_by_episode": consistency_trend(logs),
        "name_reports": [report.__dict__ for report in name_reports(merged)],
    }
