"""Renders the English task spec. Deterministic: the same slots give the same spec."""

from __future__ import annotations

import os
import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

from jinja2 import Environment, StrictUndefined

from .clarify import effective, normalize_slots
from .models import Locale, SlotValue, TaskTemplate

_BASE = """\
{%- for s in sections %}
## {{ s.title }}
{% if s.style == "paragraph" -%}
{{ s.lines | join(" ") }}
{% elif s.style == "code" -%}
```
{{ s.lines | join("\\n") }}
```
{% else -%}
{% for item in s.lines -%}
{% if s.style == "bullets" %}- {{ item }}
{% elif s.style == "checklist" %}- [ ] {{ item }}
{% elif s.style == "numbered" %}{{ loop.index }}. {{ item }}
{% endif %}
{%- endfor %}
{%- endif %}
{%- if loop.first and context_lines %}
## Context
{% for line in context_lines %}- {{ line }}
{% endfor %}
{%- endif %}
{%- endfor %}
{%- if terminology %}
## Terminology
The user's words map to these names in the codebase. Use the names on the right.
{% for t in terminology %}- "{{ t.term_native }}" = `{{ t.term_en }}`
{% endfor %}
{%- endif %}
{%- if assumptions %}
## Assumptions
Not confirmed by the user. If one turns out wrong, stop and ask.
{% for a in assumptions %}- {{ a }}
{% endfor %}
{%- endif %}
{%- if ponytail %}
## Ponytail
Ponytail mode is active. Take the laziest approach that works.
{% for r in ponytail %}- {{ r }}
{% endfor %}
{%- endif %}
## How to work
{% for i in instructions %}- {{ i }}
{% endfor %}"""

_PONYTAIL_RULES = [
    "Skip anything not needed (YAGNI); prefer stdlib, native platform features, then already-installed dependencies.",
    "Do not add dependencies or unrequested abstractions; make the smallest diff.",
    "Leave one runnable check for non-trivial logic.",
]


def ponytail_active(cwd: Path | str | None = None) -> bool:
    """ponytail marks itself active with a flag file or AGENTS.md; PROMPTBRIDGE_PONYTAIL_FLAG overrides."""
    flag = os.environ.get("PROMPTBRIDGE_PONYTAIL_FLAG")
    if flag is not None:
        p = Path(flag)
        return p.exists() and p.read_text(encoding="utf-8", errors="ignore").strip().lower() != "off"

    candidate_flags = [
        Path.home() / ".claude" / ".ponytail-active",
        Path.home() / ".cursor" / ".ponytail-active",
        Path.home() / ".qoder" / ".ponytail-active",
        Path.home() / ".codebuddy" / ".ponytail-active",
        Path.home() / ".config" / "opencode" / ".ponytail-active",
    ]
    for candidate in candidate_flags:
        if candidate.exists():
            try:
                mode = candidate.read_text(encoding="utf-8", errors="ignore").strip().lower()
                if mode and mode != "off":
                    return True
            except OSError:
                pass

    dirs_to_check = []
    if cwd:
        dirs_to_check.append(Path(cwd).expanduser().resolve())
    dirs_to_check.append(Path.cwd().resolve())

    for d in dirs_to_check:
        curr: Path | None = d
        while curr:
            agents = curr / "AGENTS.md"
            if agents.exists():
                try:
                    txt = agents.read_text(encoding="utf-8", errors="ignore").lower()
                    if "ponytail" in txt or "lazy senior dev" in txt:
                        return True
                except OSError:
                    pass
            if (curr / ".git").exists() or curr.parent == curr:
                break
            curr = curr.parent

    return False


_env = Environment(undefined=StrictUndefined, keep_trailing_newline=False, trim_blocks=False)
_tmpl = _env.from_string(_BASE)


MODELS = {"sonnet": "claude-sonnet-5-5", "opus": "claude-opus-5-5"}
# ponytail: substring match on English slot text, so "author" counts as auth; the user can change the route.
_RISK = re.compile(r"\w*(auth|secur|payment|money|production|migrat|delet)\w*")


def pick_route(task_type: str, n_files: int, has_cause: bool, text: str) -> dict:
    """Model + effort for carrying out the spec. First match wins; effort never goes above xhigh."""
    risk = _RISK.search(text.lower())
    if task_type == "explain":
        return {"model_alias": None, "model_id": None, "effort": None,
                "reason": "Explaining needs no new agent; answer in the current session."}
    if risk:
        alias, effort, reason = "opus", "xhigh", f"Touches a risky area ({risk.group()!r})."
    elif task_type == "bug_fix" and not has_cause:
        alias, effort, reason = "opus", "xhigh", "Bug with an unknown cause; needs investigation."
    elif task_type == "refactor" and n_files >= 3:
        alias, effort, reason = "opus", "xhigh", f"Refactor across {n_files} files."
    elif task_type in ("test", "bug_fix"):
        alias, effort, reason = "sonnet", "high", ("Writing tests." if task_type == "test"
                                                   else "Bug with a known cause.")
    elif 1 <= n_files <= 2:
        alias, effort, reason = "sonnet", "medium", f"Small change in {n_files} file(s)."
    elif task_type == "feature":
        alias, effort, reason = "opus", "high", "New feature of unknown or wide size."
    else:
        alias, effort, reason = "sonnet", "medium", "Routine change."
    return {"model_alias": alias, "model_id": MODELS[alias], "effort": effort, "reason": reason}


@dataclass
class CompileResult:
    spec_markdown: str
    missing_required: list[str]
    assumptions: list[str]
    warnings: list[str] = field(default_factory=list)
    route: dict = field(default_factory=dict)


def _as_items(value) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        return [value.strip()] if value.strip() else []
    return [str(v).strip() for v in value if str(v).strip()]


def _non_latin(text: str) -> bool:
    """True if text contains letters outside Latin scripts — a sign the host forgot to translate."""
    for ch in text:
        if ch.isalpha() and ord(ch) > 0x24F:
            name = unicodedata.name(ch, "")
            if "LATIN" not in name:
                return True
    return False


def _clean(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def compile_spec(
    template: TaskTemplate,
    slots: dict[str, SlotValue],
    locale: Locale,
    repo_context: dict | None = None,
    glossary_hits: list[dict] | None = None,
    ponytail: bool | None = None,
    cwd: Path | str | None = None,
) -> CompileResult:
    slots, warnings = normalize_slots(template, slots)
    missing_required: list[str] = []
    assumptions: list[str] = []

    title_of = {slot: sec.title for sec in template.sections for slot in sec.slots}
    inferred_titles: list[str] = []

    # Resolve each slot to the items that will be printed.
    resolved: dict[str, list[str]] = {}
    given: dict[str, list[str]] = {}  # only what the user or host wrote, for routing
    for name, spec in template.slots.items():
        sv = slots.get(name)
        state = effective(spec, sv)
        if state in ("stated", "inferred"):
            items = given[name] = _as_items(sv.value_en)  # type: ignore[union-attr]
            if state == "inferred" and spec.risk in ("high", "medium") and name in title_of:
                if title_of[name] not in inferred_titles:
                    inferred_titles.append(title_of[name])
        elif state == "default":
            items = _as_items(spec.default)
        else:  # missing
            items = _as_items(spec.fallback)
            if spec.required:
                missing_required.append(name)
                assumptions.append(
                    f"Not specified: {spec.description} Choose a sensible option and state it before you start."
                )
        resolved[name] = [_clean(i) for i in items]
        for item in resolved[name]:
            if locale.base != "en" and _non_latin(item):
                warnings.append(f"Slot {name!r} still contains untranslated text: {item[:60]!r}")

    if inferred_titles:
        assumptions.insert(0, "Inferred from context, not stated by the user: " + ", ".join(inferred_titles) + ".")

    sections = []
    for sec in template.sections:
        items = [i for slot in sec.slots for i in resolved.get(slot, [])]
        if items:
            sections.append({"title": sec.title, "style": sec.style, "lines": items})

    context_lines = []
    rc = repo_context or {}
    if rc.get("stack"):
        context_lines.append("Stack: " + ", ".join(rc["stack"]))
    if rc.get("test_frameworks"):
        context_lines.append("Tests: " + ", ".join(rc["test_frameworks"]))
    if resolved.get("files"):
        context_lines.append("Likely files: " + ", ".join(f"`{f}`" for f in resolved["files"]))

    instructions = list(template.instructions)
    instructions.append("If anything in this spec is ambiguous or conflicts with the code, ask before guessing.")
    if locale.needs_communication_line:
        instructions.append(_clean(locale.communication_line))

    md = _tmpl.render(
        sections=sections,
        context_lines=context_lines,
        terminology=glossary_hits or [],
        assumptions=assumptions,
        instructions=instructions,
        ponytail=_PONYTAIL_RULES if (ponytail_active(cwd) if ponytail is None else ponytail) else [],
    )
    md = re.sub(r"\n{3,}", "\n\n", md).strip() + "\n"
    route = pick_route(
        template.task_type,
        len(given.get("files", [])),
        bool(given.get("cause")),
        " ".join(i for items in given.values() for i in items),
    )
    return CompileResult(md, missing_required, assumptions, warnings, route)
