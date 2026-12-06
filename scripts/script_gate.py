#!/usr/bin/env python3
"""Script-review gate — deterministic checks a script must pass before render.

Usage:
    python3 scripts/script_gate.py <script.md>

The full production gate also includes a human/AI narrative review
(coherence, visual-teaches-the-right-math, hook quality). This standalone
checker covers the parts that can be decided mechanically:

  G1  EVERY NUMBER SOURCED — a line containing a digit must carry a
      [source: ...] marker or a {{claim:...}} tag (headings exempt).
  G2  CLAIMS MATCH THE DATA — {{claim:name=value}} tags are recomputed
      from the sample model (monthly contribution, annual rate, years):
      contributed = monthly*12*years and end_value = future value of the
      monthly series. A claim that disagrees with the math fails.
  G3  CLAIM CONSISTENCY — the same claim name with two different values
      anywhere in the script fails (one video, one set of figures).
  G4  HOOK ABSOLUTES — the Hook section must not promise absolutes
      (guaranteed / always / never / risk-free / everyone will ...).
      A hook that needs retracting later was the wrong hook.
  G5  NO ADVICE LANGUAGE — recommendation phrasing (buy now, sell now,
      we recommend, guaranteed return, ...) fails anywhere.
  G6  MECHANISM STATED — a "mechanism" beat must exist and explain the
      why (contains "because" and at least 8 words).
  G7  DISCLAIMER PRESENT — the script must carry a "not financial
      advice" / "not advice" disclaimer line.
  G8  PAYOFF NUMBERS ON SCREEN — the formatted end_value and contributed
      figures from the claims must appear in the script text, so the
      words and the chart cannot drift apart.

Exit 0 = pass, 1 = fail (with one line per violation).
"""
import re
import sys
from pathlib import Path

CLAIM_RE = re.compile(r"\{\{claim:([a-z_]+)=([0-9]+(?:\.[0-9]+)?)\}\}")
SOURCE_RE = re.compile(r"\[source:[^\]]+\]")
DIGIT_RE = re.compile(r"\d")

HOOK_ABSOLUTES = [
    "guaranteed",
    "always",
    "never",
    "risk-free",
    "risk free",
    "everyone will",
    "can't lose",
    "cannot lose",
    "secret",
]

ADVICE_PHRASES = [
    "buy now",
    "sell now",
    "we recommend",
    "i recommend",
    "you should buy",
    "you should sell",
    "guaranteed return",
    "guaranteed profit",
    "will make you rich",
    "get rich",
]


def future_value(monthly: float, annual_rate_pct: float, years: float) -> float:
    r = annual_rate_pct / 100.0 / 12.0
    n = int(years * 12)
    if r == 0:
        return monthly * n
    return monthly * ((1 + r) ** n - 1) / r


def sections(text: str) -> dict:
    """Split markdown into {lowercased heading: body} for ## sections."""
    out = {}
    current = ""
    buf = []
    for line in text.splitlines():
        if line.startswith("## "):
            out[current] = "\n".join(buf)
            current = line[3:].strip().lower()
            buf = []
        else:
            buf.append(line)
    out[current] = "\n".join(buf)
    return out


def check(text: str) -> list:
    failures = []
    lines = text.splitlines()
    secs = sections(text)

    # G1: every number sourced
    for i, line in enumerate(lines, 1):
        if line.lstrip().startswith("#"):
            continue
        if DIGIT_RE.search(line) and not SOURCE_RE.search(line) and not CLAIM_RE.search(line):
            failures.append(
                f"G1 line {i}: number without [source: ...] or {{{{claim:...}}}}: {line.strip()!r}"
            )

    # G2/G3: claims recomputed + consistent
    claims = {}
    for name, value in CLAIM_RE.findall(text):
        v = float(value)
        if name in claims and claims[name] != v:
            failures.append(
                f"G3 claim {name!r} has conflicting values {claims[name]} and {v}"
            )
        claims[name] = v
    for required in ("monthly", "rate", "years"):
        if required not in claims:
            failures.append(f"G2 missing required claim {required!r}")
    if all(k in claims for k in ("monthly", "rate", "years")):
        expected_contrib = claims["monthly"] * 12 * claims["years"]
        expected_end = round(future_value(claims["monthly"], claims["rate"], claims["years"]))
        if "contributed" in claims and claims["contributed"] != expected_contrib:
            failures.append(
                f"G2 claim contributed={claims['contributed']:.0f} != "
                f"monthly*12*years={expected_contrib:.0f}"
            )
        if "end_value" in claims and abs(claims["end_value"] - expected_end) > 1:
            failures.append(
                f"G2 claim end_value={claims['end_value']:.0f} != recomputed "
                f"future value {expected_end}"
            )
        # G8: payoff figures appear in the spoken text
        body = CLAIM_RE.sub("", text)
        for label, val in (("end_value", expected_end), ("contributed", int(expected_contrib))):
            if f"{val:,}" not in body and str(val) not in body:
                failures.append(
                    f"G8 payoff figure {label}={val:,} never appears in the script text"
                )

    # G4: hook absolutes
    hook = secs.get("hook", "")
    if not hook.strip():
        failures.append("G4 no ## Hook section found")
    for phrase in HOOK_ABSOLUTES:
        if phrase in hook.lower():
            failures.append(f"G4 hook contains absolute/promise phrase {phrase!r}")

    # G5: advice language anywhere
    lowered = text.lower()
    for phrase in ADVICE_PHRASES:
        if phrase in lowered:
            failures.append(f"G5 advice language found: {phrase!r}")

    # G6: mechanism stated
    mech = ""
    for name, body in secs.items():
        if "mechanism" in name:
            mech = body
    if not mech:
        failures.append("G6 no mechanism beat found (## Beat: mechanism)")
    elif "because" not in mech.lower() or len(mech.split()) < 8:
        failures.append("G6 mechanism beat must state the why (use 'because', >= 8 words)")

    # G7: disclaimer
    if "not financial advice" not in lowered and "not advice" not in lowered:
        failures.append("G7 disclaimer missing ('not financial advice' / 'not advice')")

    return failures


def main(argv: list) -> int:
    if len(argv) != 2:
        print("usage: script_gate.py <script.md>")
        return 2
    path = Path(argv[1])
    failures = check(path.read_text(encoding="utf-8"))
    if failures:
        print(f"SCRIPT GATE: FAIL ({len(failures)} violation(s))")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("SCRIPT GATE: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
