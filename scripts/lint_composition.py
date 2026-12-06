#!/usr/bin/env python3
"""Composition lint — fails the build on visual defects before any render.

Usage:
    python3 scripts/lint_composition.py [src-dir ...]
    (no args: ./src)

Checks:
  C1  STATIONED ARROWHEAD — a <polygon>/<circle> with literal fixed coords
      whose opacity is bound to a line-draw progress variable. The head
      fades in at its destination while the shaft is still travelling
      toward it. Arrowheads must come from DrawnArrow, where the head
      rides the line tip. DrawnArrow.tsx itself is exempt (it is the
      blessed implementation).
  C2  DRAWN LINES MUST USE DrawnArrow — any file that draws a line via
      strokeDashoffset must import DrawnArrow, and DrawnArrow.tsx must
      exist in the same src dir.
  C3  NO REMOTE IMAGES — <Img>/<img> with an http(s) src. Images are
      local files or code-drawn.
  C4  NO COLOR EMOJI — codepoints U+1F000-U+1FAFF / U+2700-U+27BF render
      as tofu in headless-Chrome render containers. Geometric glyphs
      (U+25BC, U+25B2, U+2212) are fine and are not flagged.

Exit 0 = pass, 1 = fail (with file:line for every violation).
"""
import re
import sys
from pathlib import Path

EMOJI_RE = re.compile(r"[\U0001F000-\U0001FAFF\u2700-\u27BF]")
TAG_RE = re.compile(r"<(polygon|circle)\b[^>]*>", re.DOTALL)
OPACITY_RE = re.compile(r"opacity=\{([A-Za-z_][A-Za-z0-9_]*)\}")
DASHOFF_RE = re.compile(r"strokeDashoffset=\{\s*1\s*-\s*([A-Za-z_][A-Za-z0-9_]*)\s*\}")
LITERAL_POINTS_RE = re.compile(r'points="[\d\s,\.\-]+"')
LITERAL_CX_RE = re.compile(r"cx=\{(\d+(?:\.\d+)?)\}")
LITERAL_CY_RE = re.compile(r"cy=\{(\d+(?:\.\d+)?)\}")
IMG_REMOTE_RE = re.compile(r"<(?:Img|img)\b[^>]*src=\{?['\"]https?://", re.DOTALL)


def line_no(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


def check_file(path: Path, failures: list) -> None:
    text = path.read_text(encoding="utf-8")
    is_arrow_file = path.name == "DrawnArrow.tsx"
    prog_vars = set(DASHOFF_RE.findall(text))
    for m in OPACITY_RE.finditer(text):
        if "prog" in m.group(1).lower():
            prog_vars.add(m.group(1))
    has_draw = bool(DASHOFF_RE.search(text))
    uses_arrow = "DrawnArrow" in text

    if not is_arrow_file:
        for m in TAG_RE.finditer(text):
            tag = m.group(0)
            om = OPACITY_RE.search(tag)
            if not om or om.group(1) not in prog_vars:
                continue
            literal = bool(LITERAL_POINTS_RE.search(tag)) or (
                LITERAL_CX_RE.search(tag) and LITERAL_CY_RE.search(tag)
            )
            if literal:
                failures.append(
                    f"{path}:{line_no(text, m.start())}: C1 STATIONED HEAD — "
                    f"<{m.group(1)}> with fixed coords fades in on progress "
                    f"variable '{om.group(1)}' while the line draws. "
                    f"Use DrawnArrow so the head rides the line tip."
                )
    if has_draw and not uses_arrow and not is_arrow_file:
        failures.append(
            f"{path}: C2 DRAWN LINE WITHOUT DrawnArrow — this file draws a "
            f"line via strokeDashoffset but never imports DrawnArrow. "
            f"Route every arrow through the shared component."
        )
    for m in IMG_REMOTE_RE.finditer(text):
        failures.append(
            f"{path}:{line_no(text, m.start())}: C3 REMOTE IMAGE — Img/img "
            f"with an http(s) src. Images must be local files or code-drawn."
        )
    for m in EMOJI_RE.finditer(text):
        failures.append(
            f"{path}:{line_no(text, m.start())}: C4 COLOR EMOJI — "
            f"{m.group(0)!r} renders as tofu in headless render containers. "
            f"Draw it as SVG."
        )


def check_dir(src_dir: Path, failures: list) -> None:
    if not src_dir.is_dir():
        failures.append(f"C2 {src_dir} is not a directory")
        return
    tsx_files = sorted(src_dir.glob("*.tsx"))
    for tsx in tsx_files:
        check_file(tsx, failures)
    needs_arrow = any(
        "DrawnArrow" in p.read_text(encoding="utf-8")
        or DASHOFF_RE.search(p.read_text(encoding="utf-8"))
        for p in tsx_files
    )
    if needs_arrow and not (src_dir / "DrawnArrow.tsx").exists():
        failures.append(
            f"{src_dir}: C2 DrawnArrow.tsx missing — compositions that draw "
            f"lines need the shared tip-riding arrow component in src/."
        )


def main(argv: list) -> int:
    src_dirs = [Path(a) for a in argv[1:]] or [Path("src")]
    failures: list = []
    for src_dir in src_dirs:
        check_dir(src_dir, failures)
    if failures:
        print(f"COMPOSITION LINT: FAIL ({len(failures)} violation(s))")
        for f in failures:
            print(f"  - {f}")
        return 1
    print(f"COMPOSITION LINT: PASS ({len(src_dirs)} src dir(s) checked)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
