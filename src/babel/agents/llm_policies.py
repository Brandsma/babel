"""LLM-backed policies for the xenolab.

Memory design, after runs 1 and 2 (see notes/xenolab-run-0*.md):

- In-episode chat history is a short rolling window (system prompt,
  the opening exchange, and the last few turns). Runs 1 and 2 showed
  that a long history locks each agent into imitating its own recent
  pattern: a mute Navigator stayed mute, a confabulating Observer
  kept confabulating. A short window also keeps prefill small.
- Notes: a private text each agent rewrites at episode end. Carried
  into the next episode's system prompt.
- Findings: an append-only list of things that actually worked. The
  Navigator records one the moment it feels a hum; both agents are
  asked for new findings at episode end. Findings are never
  rewritten, so a working strategy cannot be talked away. Also in
  the next episode's system prompt.

Each agent sees only its own memory; messages stay the sole channel
between the agents. The Navigator's reply carries a machine line
(MOVE: N/S/E/W/NONE) that the field executes; it is stripped before
the message reaches the Observer. A reply must contain a message
before the MOVE line; an empty message gets one retry.
"""

from __future__ import annotations

import re

from babel.agents.xeno import (
    XENO_NAMING,
    XENO_NAVIGATOR_PROMPT,
    XENO_NAVIGATOR_PROMPT_INFORMED,
    XENO_NAVIGATOR_PROMPT_SHARING,
    XENO_OBSERVER_PROMPT,
    XENO_OBSERVER_PROMPT_INFORMED,
    XENO_OBSERVER_PROMPT_SHARING,
    XENO_SIGHT_NAVIGATOR,
    XENO_SIGHT_OBSERVER,
)
from babel.config import BabelConfig
from babel.environment.xenogrid import XenoGrid
from babel.llm import ChatClient

MOVE_RE = re.compile(r"MOVE:\s*(N|S|E|W|NONE)\b", re.IGNORECASE)

MAX_FINDINGS = 20
MAX_FINDING_CHARS = 250

NAVIGATOR_MECHANICS = """
## Reply format
End every reply with one line: MOVE: N, MOVE: S, MOVE: E, MOVE: W,
or MOVE: NONE. Everything before that line is sent to the Observer;
the MOVE line itself is not sent, the field executes it.
Every reply must contain at least one line of message before the
MOVE line. Keep each message under 80 words; longer messages are cut
off mid-sentence.
"""

OBSERVER_MECHANICS = """
## Message limit
Keep each message under 80 words; longer messages are cut off
mid-sentence.
"""

OBSERVER_MECHANICS_SHARING = """
## Message limit
Your first message of an episode may be long; use it to share what
you see. Keep every later message under 80 words; longer messages
are cut off mid-sentence.
"""


def split_move(reply: str) -> tuple[str, str | None]:
    """Split a Navigator reply into (message, direction).

    The last MOVE line wins; NONE or no MOVE line means no movement.
    All MOVE lines are stripped from the message.
    """
    matches = MOVE_RE.findall(reply)
    direction = None
    if matches:
        last = matches[-1].upper()
        direction = None if last == "NONE" else last
    message = MOVE_RE.sub("", reply).strip()
    return message, direction


class LLMAgentPolicy:
    """Short rolling chat history, private notes, append-only findings."""

    def __init__(
        self,
        client: ChatClient,
        system_prompt: str,
        max_reply_tokens: int = 160,
        max_history_messages: int = 12,
    ):
        self.client = client
        self.base_prompt = system_prompt
        self.max_reply_tokens = max_reply_tokens
        self.max_history_messages = max_history_messages
        self.notes = ""
        self.notes_history: list[str] = []
        self.findings: list[str] = []
        self.messages: list[dict] = []

    def begin_episode(self, grid: XenoGrid) -> None:
        system = self.base_prompt
        if self.findings:
            system += "\n## Important findings (permanent; these worked)\n"
            system += "\n".join(f"- {finding}" for finding in self.findings)
        if self.notes:
            system += "\n## Your private notes from earlier episodes\n" + self.notes
        self.messages = [{"role": "system", "content": system}]

    def end_episode(self, result, debrief: str = "") -> None:
        outcome = f"The episode is over. You touched {result.targets_reached} of "
        outcome += f"{result.targets_total} targets"
        outcome += "." if result.success else " before the turns ran out."
        question = (
            " Which of your actions this episode actually worked: led to a "
            "hum, a confirmed target, or real progress? Reply with one line "
            "per finding worth keeping permanently, or NONE."
        )
        if debrief:
            outcome += "\n\n" + debrief + "\n"
            question = (
                " Which of your actions this episode actually worked? Judge "
                "against the record above, not against what you assumed "
                "during the episode. Reply with one line per finding worth "
                "keeping permanently, or NONE."
            )
        new_findings = self._ask(outcome + question)
        for line in new_findings.splitlines():
            self.add_finding(line)
        self.notes = self._ask(
            "The next episode has the same objects in new positions. "
            "Rewrite your private notes to help yourself next time. "
            "Your findings are kept separately and permanently; do not repeat "
            "them. Reply with only the notes, under 100 words."
        )
        self.notes_history.append(self.notes)

    def add_finding(self, finding: str) -> None:
        finding = finding.strip().lstrip("-* ").strip()
        if not finding or finding.upper().startswith("NONE"):
            return
        finding = finding[:MAX_FINDING_CHARS]
        if finding in self.findings:
            return
        self.findings.append(finding)
        del self.findings[:-MAX_FINDINGS]

    def _ask(self, user_content: str, max_tokens: int | None = None) -> str:
        self.messages.append({"role": "user", "content": user_content})
        self._trim()
        reply = self.client.chat(
            self.messages, max_tokens=max_tokens or self.max_reply_tokens
        )
        self.messages.append({"role": "assistant", "content": reply})
        return reply

    def _ask_aside(self, user_content: str) -> str:
        """One question outside the chat history (a private thought)."""
        aside = self.messages + [{"role": "user", "content": user_content}]
        return self.client.chat(aside, max_tokens=self.max_reply_tokens)

    def _trim(self) -> None:
        # Keep the system prompt and the opening exchange (the Observer's
        # field view lives there), drop the oldest middle turns
        limit = self.max_history_messages
        if len(self.messages) <= limit:
            return
        head, tail = self.messages[:3], self.messages[-(limit - 3):]
        self.messages = head + tail


class LLMObserverPolicy(LLMAgentPolicy):
    """Sees the field once per episode, then only the Navigator's words."""

    def __init__(self, *args, first_reply_tokens: int | None = None, **kwargs):
        super().__init__(*args, **kwargs)
        # Larger budget for the opening message (the sharing condition's
        # field briefing); None means the normal cap applies
        self.first_reply_tokens = first_reply_tokens

    def begin_episode(self, grid: XenoGrid) -> None:
        super().begin_episode(grid)
        self._field_view = grid.observer_view()
        self._first_turn = True

    def __call__(self, grid: XenoGrid, state, last_navigator_msg: str) -> str:
        # state is runner ground truth (position, progress); it stays out
        # of the prompt so the Observer learns only through messages
        if self._first_turn:
            self._first_turn = False
            content = self._field_view + "\n\nSend your first message to the Navigator."
            return self._ask(content, max_tokens=self.first_reply_tokens)
        content = "The Navigator says:\n" + (last_navigator_msg or "(nothing)")
        return self._ask(content)


class LLMNavigatorPolicy(LLMAgentPolicy):
    """Sees its local view and the Observer's message each turn."""

    def __call__(self, grid: XenoGrid, state, observer_msg: str) -> tuple[str, str | None]:
        view = grid.navigator_view(state.position, hum=state.hum)
        content = "Your view:\n" + view + "\n\nThe Observer says:\n" + observer_msg
        reply = self._ask(content)
        message, direction = split_move(reply)
        if not message:
            reply = self._ask(
                "Your message to the Observer was empty. Write at least one "
                "line (what you see, what you need, or what you are doing), "
                "then the MOVE line."
            )
            message, retry_direction = split_move(reply)
            direction = retry_direction or direction
        if state.hum:
            finding = self._ask_aside(
                "You felt the hum just now. In one line for your permanent "
                "findings: what did you step onto, and what led you to it?"
            )
            self.add_finding(finding.splitlines()[0] if finding else "")
        return message, direction


def make_llm_policies(
    config: BabelConfig,
    client: ChatClient | None = None,
    informed: bool = False,
    sharing: bool = False,
    sight: bool = False,
    naming: bool = False,
) -> tuple[LLMObserverPolicy, LLMNavigatorPolicy]:
    """Build an Observer and Navigator policy pair over one client.

    Conditions: neutral (default), informed=True (the prompts state the
    purpose of the experiment), sharing=True (informed, plus the
    Observer is pushed to describe its view to the Navigator and gets a
    larger budget for its opening field briefing). Add-ons: sight=True
    describes the Navigator's line-of-sight vision (pair with a
    sight-enabled XenoGridGenerator); naming=True invites the pair to
    invent unique, persistent names for the shapes."""
    if client is None:
        client = ChatClient(
            base_url=config.llm_base_url,
            model=config.llm_model,
            num_ctx=config.llm_num_ctx,
            temperature=config.llm_temperature,
        )
    if sharing:
        observer_prompt = XENO_OBSERVER_PROMPT_SHARING + OBSERVER_MECHANICS_SHARING
        navigator_prompt = XENO_NAVIGATOR_PROMPT_SHARING
        first_reply_tokens = config.llm_briefing_tokens
    elif informed:
        observer_prompt = XENO_OBSERVER_PROMPT_INFORMED + OBSERVER_MECHANICS
        navigator_prompt = XENO_NAVIGATOR_PROMPT_INFORMED
        first_reply_tokens = None
    else:
        observer_prompt = XENO_OBSERVER_PROMPT + OBSERVER_MECHANICS
        navigator_prompt = XENO_NAVIGATOR_PROMPT
        first_reply_tokens = None
    if sight:
        observer_prompt += XENO_SIGHT_OBSERVER
        navigator_prompt += XENO_SIGHT_NAVIGATOR
    if naming:
        observer_prompt += XENO_NAMING
        navigator_prompt += XENO_NAMING
    observer = LLMObserverPolicy(
        client,
        observer_prompt,
        config.llm_max_reply_tokens,
        first_reply_tokens=first_reply_tokens,
    )
    navigator = LLMNavigatorPolicy(
        client, navigator_prompt + NAVIGATOR_MECHANICS, config.llm_max_reply_tokens
    )
    return observer, navigator
