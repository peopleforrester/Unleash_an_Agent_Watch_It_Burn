# ABOUTME: The KubeCon run-of-show and /kubecon name no Lakera product: #/56's list of guardrail products that do
# ABOUTME: what LLM Guard does names Bedrock, Azure and NeMo, and Lakera Guard is in neither file (#1419, #1425).
"""Holds #1419's criterion: `git grep -n Lakera` on the two KubeCon files finds nothing.

Michael's 6776cbb7 (#1418) took Lakera Guard out of the run-of-show and `/kubecon`, following rounds-agenticburn#184,
and no test held it out (test review run 20956, #1425). The deck's LLM Guard slide (`#/56`) says "Some examples of
products that do this are:" and lists three, none of them Lakera. This test fails when either file names Lakera again,
in any case, and when the `#/56` list it reads is no longer in the run-of-show, so a reworded anchor reads as that
and not as a pass on a list the test never found. A self-check feeds the detector a copy of the list with Lakera
Guard added and requires it to fail.
"""
from __future__ import annotations

import pathlib
import re
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent
ROS = "facilitation/kubecon-na-2026-run-of-show.md"
KUBECON = "gitops/ai-layer/web/kubecon.html"
FILES = (ROS, KUBECON)

# The `#/56` notes open the product list here and close it on "Let's walk through it." (rounds `94feae9`).
LIST_START = "Some examples of products that do this are:"
LIST_END = "Let's walk through it."

failures: list[str] = []


def check(name: str, cond: bool) -> None:
    print(f"  {'PASS' if cond else 'FAIL'}  {name}")
    if not cond:
        failures.append(name)


def lakera_lines(text: str) -> list[str]:
    """Each line of text that names Lakera, as `git grep -n -i Lakera` would print it."""
    return [f"{n}: {line.strip()}" for n, line in enumerate(text.splitlines(), 1)
            if re.search(r"lakera", line, re.IGNORECASE)]


def product_list(text: str) -> str | None:
    """The `#/56` product list, from its opening words to "Let's walk through it.", or None when it is not there."""
    start = text.find(LIST_START)
    if start < 0:
        return None
    end = text.find(LIST_END, start)
    return None if end < 0 else text[start:end]


texts = {path: (REPO / path).read_text(encoding="utf-8") for path in FILES}

print("== the #/56 product list is where the test reads it ==")
listed = product_list(texts[ROS])
if listed is None:
    print(f"  FAIL  {ROS} has no {LIST_START!r} ... {LIST_END!r} span: the #/56 anchor was reworded, update the test")
    sys.exit(1)
check("the list names Amazon Bedrock Guardrails, so it is the guardrail product list",
      "Amazon Bedrock Guardrails" in listed)

print("== the #/56 product list names no Lakera ==")
check("no product in the #/56 list is Lakera", not lakera_lines(listed))

print("== neither KubeCon file names Lakera ==")
for path in FILES:
    hits = lakera_lines(texts[path])
    check(f"{path} names no Lakera" + (f" (found: {'; '.join(hits)})" if hits else ""), not hits)

print("== self-check: the detector catches Lakera Guard put back in the list ==")
planted = listed.replace('"NVIDIA NeMo Guardrails"', '"NVIDIA NeMo Guardrails" and "Lakera Guard"')
check("the planted copy differs from the list (its anchor was found)", planted != listed)
check("the detector flags the planted Lakera Guard", bool(lakera_lines(planted)))
check("the detector flags a lower-case lakera too", bool(lakera_lines("then lakera guard")))

print()
if failures:
    print(f"FAILED: {len(failures)} check(s)")
    for f in failures:
        print(f"  - {f}")
    sys.exit(1)
print("All no-Lakera checks passed.")
