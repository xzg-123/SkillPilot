"""Outcome-blind answer normalization used for candidate agreement only."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import re
import unicodedata


PARSE_FAIL = "PARSE_FAIL"
_NUMBER = re.compile(r"^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?$")
_CHOICE = re.compile(r"^\(?\s*([a-z])\s*\)?[.)]?$", re.IGNORECASE)
_ANSWER_MARKER = re.compile(r"(?:the\s+answer\s+is|therefore,?\s+the\s+answer\s+is)\s*:\s*(.*)", re.IGNORECASE)
_EMPTY_TERMINAL = " .,!?:;。！？，；："


@dataclass(frozen=True)
class NormalizedAnswer:
    raw: str
    extracted: str
    normalized: str
    kind: str
    source: str

    @property
    def is_parse_fail(self) -> bool:
        return self.normalized == PARSE_FAIL


def _last_nonempty_line(raw: str) -> str:
    for line in reversed(raw.splitlines()):
        if line.strip():
            return line.strip()
    return ""


def extract_outcome(raw: str) -> tuple[str, str]:
    """Apply the specified outcome-only extraction priority, without inference."""
    last_line = _last_nonempty_line(raw)
    if re.match(r"^\s*FINAL_ANSWER\s*:", last_line, re.IGNORECASE):
        return re.sub(r"^\s*FINAL_ANSWER\s*:\s*", "", last_line, flags=re.IGNORECASE), "final_answer_line"

    matches = list(_ANSWER_MARKER.finditer(raw))
    if matches:
        return matches[-1].group(1).strip(), "answer_marker"
    return last_line, "last_nonempty_line"


def _decimal_canonical(value: str) -> str | None:
    if not _NUMBER.fullmatch(value):
        return None
    try:
        decimal = Decimal(value)
    except InvalidOperation:
        return None
    if not decimal.is_finite():
        return None
    if decimal == 0:
        return "0"
    out = format(decimal.normalize(), "f")
    if "." in out:
        out = out.rstrip("0").rstrip(".")
    return out


def _text_canonical(value: str) -> str:
    value = unicodedata.normalize("NFKC", value)
    value = " ".join(value.split()).casefold()
    return value.rstrip(_EMPTY_TERMINAL).strip()


def normalize_outcome(raw: str) -> NormalizedAnswer:
    raw = "" if raw is None else str(raw)
    extracted, source = extract_outcome(raw)
    candidate = unicodedata.normalize("NFKC", extracted).strip()
    if not candidate:
        return NormalizedAnswer(raw, extracted, PARSE_FAIL, "parse_fail", source)

    lower = candidate.casefold()
    if lower in {"true", "yes"}:
        return NormalizedAnswer(raw, extracted, "true", "boolean", source)
    if lower in {"false", "no"}:
        return NormalizedAnswer(raw, extracted, "false", "boolean", source)

    choice = _CHOICE.fullmatch(candidate)
    if choice:
        return NormalizedAnswer(raw, extracted, choice.group(1).casefold(), "choice", source)

    if candidate.startswith("[") and candidate.endswith("]"):
        items = [part.strip() for part in candidate[1:-1].split(",")]
        normalized_items = [_decimal_canonical(item) for item in items]
        if items and all(item is not None for item in normalized_items):
            return NormalizedAnswer(raw, extracted, "[" + ",".join(normalized_items) + "]", "numeric_list", source)

    number = _decimal_canonical(candidate)
    if number is not None:
        return NormalizedAnswer(raw, extracted, number, "number", source)

    text = _text_canonical(candidate)
    if not text:
        return NormalizedAnswer(raw, extracted, PARSE_FAIL, "parse_fail", source)
    return NormalizedAnswer(raw, extracted, text, "text", source)
