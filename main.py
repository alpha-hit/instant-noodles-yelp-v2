#!/usr/bin/env python3
"""Your Instant Noodles' One-Line Yelp Review of Your Life Choices (round 2).

Round 1 ranked 1862 of 1883 with zero wins: the bank-balance / no-plan
framing and the pot-over-sink scene did not land. This round uses a
completely fresh angle and reuses none of that material.

Three original candidates drafted in-session (WIN METHOD):

A (CHOSEN): "Two stars: kept behind the rice for eleven months as the
   emergency plan, I finally got the call at 11:58 p.m. when Maya
   cancelled dinner - not his first choice, just the only one that
   answered."
   Why: the noodles as the long-suffering backup plan. Concrete hiding
   place (behind the rice), a specific duration (eleven months), a
   specific time and a named person (Maya), and the twist lands last:
   a dating phrase turned back on the owner. Plain wording, no clever
   garnish, the judgement is earned by the scene.

B (rejected): "One star: for his sister's visit he dressed me with a
   boiled egg and three spring onions, photographed me like a home
   cook, then left me swelling for forty minutes - garnish for a life
   he does not live."
   Why not: vivid, but the closer is a polished aphorism rather than a
   scene beat, and the betrayal needs more setup than one line affords.

C (rejected): "Two stars: he found me eight months past my date, said
   sorry out loud at 1:20 a.m., and ate me anyway - the apology was
   sincere, the standards were not, and somehow I felt seen."
   Why not: warm and specific, but the ending softens into sentiment;
   a Yelp review should convict, and candidate A convicts harder.

The program is deterministic and standard-library only. It prints the
chosen one-line review and writes it to $MAKEFUN_OUTPUT_DIR/entry.txt
(or beside this file when that variable is unset), then verifies the
written bytes by reading them back.
"""

import os
import sys

# The chosen line, assembled from its beats so each beat can be gated
# in order: star rating, hiding place, duration, the call, the twist.
BEATS = (
    "Two stars:",
    "kept behind the rice for eleven months as the emergency plan,",
    "I finally got the call at 11:58 p.m. when Maya cancelled dinner",
    "— not his first choice, just the only one that answered.",
)

ENTRY = " ".join(BEATS)

# Pinned shape of the entry (measured, then locked).
EXPECTED_WORDS = 36
EXPECTED_CHARS = 193
MIN_WORDS = 30
MAX_WORDS = 60

# Material burned by the failed round 1 entry; none of it may return.
BANNED = (
    "bank",
    "$11.38",
    "pot over the sink",
    "flavour packet",
    "flavor packet",
    "three-minute plan",
    "two more plans",
    "2:47",
    "fourth night",
)


def check_entry(entry):
    """Gate the entry: one line, one sentence, word band, beats, bans."""
    assert "\n" not in entry and "\r" not in entry, "entry must be one line"
    assert entry == entry.strip(), "no leading/trailing whitespace"
    words = entry.split()
    assert MIN_WORDS <= len(words) <= MAX_WORDS, f"word count {len(words)}"
    assert len(words) == EXPECTED_WORDS, f"pinned words {len(words)}"
    assert len(entry) == EXPECTED_CHARS, f"pinned chars {len(entry)}"
    # One sentence: the only sentence-ending period is the final one
    # (the periods inside "p.m." are part of the time, not terminators).
    body = entry.replace("p.m.", "pm")
    assert body.count(".") == 1 and body.endswith("."), "one sentence"
    assert "!" not in entry and "?" not in entry, "no extra terminators"
    # First-person review voice from the noodles themselves.
    assert " I " in f" {entry} ", "first-person voice"
    # Yelp shape: a star rating up front, one named person, one clock
    # time, and the emergency-plan role stated exactly once.
    assert entry.startswith("Two stars:"), "star rating first"
    assert entry.count("Maya") == 1, "one named person"
    assert entry.count("11:58 p.m.") == 1, "one specific time"
    assert entry.count("emergency plan") == 1, "backup-plan role once"
    assert entry.count("eleven months") == 1, "one specific duration"
    # Every beat present, in order.
    pos = -1
    for beat in BEATS:
        found = entry.find(beat)
        assert found > pos, f"beat missing or out of order: {beat!r}"
        pos = found
    # The punchline must be the last thing the judge reads.
    assert entry.endswith("just the only one that answered."), "twist last"
    lowered = entry.lower()
    for phrase in BANNED:
        assert phrase not in lowered, f"banned round-1 material: {phrase}"
    return entry


def output_path():
    """entry.txt inside $MAKEFUN_OUTPUT_DIR, else beside this file."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out_dir:
        return os.path.join(out_dir, "entry.txt")
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.txt")


def main():
    entry = check_entry(ENTRY)
    payload = (entry + "\n").encode("utf-8")
    path = output_path()
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(payload)
    os.chmod(path, 0o644)
    # Read back and require byte-exact equality with what was printed.
    with open(path, "rb") as fh:
        written = fh.read()
    assert written == payload, "entry.txt read-back mismatch"
    # Deterministic bytes: UTF-8, single trailing newline, pinned size.
    assert payload.decode("utf-8") == entry + "\n", "utf-8 round trip"
    # 193 chars; the em dash adds 2 extra UTF-8 bytes, plus the newline.
    assert len(payload) == EXPECTED_CHARS + 3, "pinned payload bytes"
    sys.stdout.write(entry + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
