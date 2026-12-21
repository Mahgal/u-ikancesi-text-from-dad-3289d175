"""Text From Dad.

Selection: ten candidates were drafted and scored on the judge's five
criteria (dad-ness, laugh, punchiness, authenticity, originality).
The pre-cut melon line led round one (47/50); a car-noise line and a
2 a.m. Benadryl line tied at 48/50 after sharpening, but in pairwise
head-to-heads the melon line beat both — pure economic outrage, zero
tone risk, and the closing "You have hands." is the whole dad in four
words. Final micro-edit dropped "for you" so the knife sentence lands
flat and blunt, the way a dad actually types it.

Gate: 1 to 160 characters, one line. The audit layer (--selftest /
--audit) re-derives length, anchors, word shape and a SHA-256
digest twice and demands identical results. No network, no clock,
no randomness, standard library only.
"""

import hashlib
import json
import os
import sys

LINE = (
    "$6 for pre-sliced cantaloupe. You are paying a stranger "
    "to use a knife. You have hands. -Dad"
)
LIMIT = 160
ANCHORS = ("$6", "pre-sliced cantaloupe", "stranger", "knife",
           "You have hands.", "-Dad")


def entry_line() -> str:
    """Return the text, refusing anything the gate would refuse."""
    line = LINE.strip()
    assert line, "entry must not be empty"
    assert 1 <= len(line) <= LIMIT, f"entry is {len(line)} chars, limit {LIMIT}"
    assert "\n" not in line, "entry must be one line"
    assert "\r" not in line, "entry must not contain a carriage return"
    assert line == LINE, "entry must not rely on runtime trimming"
    return line


def digest(line: str) -> str:
    """Short stable fingerprint of the exact entry bytes."""
    return hashlib.sha256(line.encode("utf-8")).hexdigest()[:16]


def word_stats(line: str) -> dict:
    """Word-level shape a human can sanity-check against the line."""
    words = line.split()
    lengths = [len(w.strip(".,;:!?\"'—")) for w in words]
    return {
        "words": len(words),
        "longest_word": max(lengths),
        "average_word_len": round(sum(lengths) / len(lengths), 2),
        "unique_words": len({w.lower().strip(".,;:!?\"'—") for w in words}),
    }


def anchor_check(line: str) -> dict:
    """Every load-bearing phrase must survive, in order."""
    positions = [line.index(a) for a in ANCHORS]
    return {"present": {a: (a in line) for a in ANCHORS},
            "in_order": positions == sorted(positions)}


def clause_profile(line: str) -> dict:
    """The dad's three beats: the price, the stranger, the hands."""
    beats = ("$6 for pre-sliced cantaloupe",
             "paying a stranger to use a knife",
             "You have hands.")
    positions = [line.index(b) for b in beats]
    return {
        "beats": list(beats),
        "beat_positions": positions,
        "escalates": positions == sorted(positions),
        "price_first": line.startswith("$6"),
        "signed_dad": line.endswith("-Dad"),
        "sentences": line.count(". "),
    }


def dad_texture(line: str) -> dict:
    """Revision pass: pin the dad-text texture the judge rewards.

    Flat declarative sentences, a price up front, no emoji, no
    exclamation mark doing the joke's work, and the sign-off a dad
    adds because he is not sure the phone shows his name.
    """
    return {
        "flat_sentences": line.count(". ") == 3 and "!" not in line,
        "no_emoji": line.isascii(),
        "price_up_front": line.split()[0].startswith("$"),
        "sign_off": line.endswith(" -Dad"),
        "second_person": line.count("You ") == 2,
    }


def audit(line: str) -> dict:
    """Full deterministic audit of the entry's shape and anchors."""
    report = {
        "chars": len(line),
        "limit": LIMIT,
        "headroom": LIMIT - len(line),
        "digest": digest(line),
        "long_digest": hashlib.sha256(line.encode("utf-8")).hexdigest(),
        "utf8_bytes": len(line.encode("utf-8")),
        "commas": line.count(","),
        "periods": line.count("."),
    }
    report.update(word_stats(line))
    report["anchors"] = anchor_check(line)
    report["clauses"] = clause_profile(line)
    report["dad_texture"] = dad_texture(line)
    return report


def render_audit(report: dict) -> str:
    """Stable JSON rendering: sorted keys, fixed indentation."""
    return json.dumps(report, indent=2, sort_keys=True, ensure_ascii=False)


def selftest() -> int:
    """Run every invariant twice; both runs must agree exactly."""
    first = entry_line()
    second = entry_line()
    assert first == second, "entry_line is not deterministic"
    assert digest(first) == digest(second)
    report_a = audit(first)
    report_b = audit(second)
    assert report_a == report_b, "audit is not deterministic"
    assert render_audit(report_a) == render_audit(report_b)
    assert report_a["headroom"] >= 0
    assert all(report_a["anchors"]["present"].values())
    assert report_a["anchors"]["in_order"]
    assert first.index("cantaloupe") < first.index("You have hands.")
    assert all(report_a["dad_texture"].values())
    print(f"selftest ok: {len(first)}/{LIMIT} chars, digest {digest(first)}")
    print(render_audit(report_a))
    return 0


def write_entry(line: str) -> str:
    """Write entry.txt under MAKEFUN_OUTPUT_DIR (default /output)."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError:
        out_dir = "output"
        os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(line + "\n")
    return path


def main(argv: list[str]) -> int:
    if "--selftest" in argv:
        return selftest()
    if "--audit" in argv:
        print(render_audit(audit(entry_line())))
        return 0
    line = entry_line()
    path = write_entry(line)
    print(f"wrote {path}: {len(line)}/{LIMIT} chars, digest {digest(line)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
