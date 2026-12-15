"""Verify the approved local byte-exact word list and report normalized counts."""

import argparse
from dataclasses import fields
import json
from pathlib import Path

from .knowledge import default_knowledge, pilot_knowledge
from .vocabulary import WORD_LIST, index_sha256, validate_word_list


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, nargs="?", default=WORD_LIST)
    args = parser.parse_args(argv)
    try:
        parsed = validate_word_list(args.source.read_bytes())
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(2, f"Vocabulary validation failed: {exc}\n")
    index = parsed.index()
    stats = {field.name: getattr(parsed, field.name) for field in fields(parsed) if field.name != "words"}
    stats.update(accepted=len(parsed.words), index_sha256=index_sha256(parsed.words))
    for label, knowledge in (("r12_overlap", default_knowledge()), ("r13_overlap", pilot_knowledge())):
        stats[label] = sum(index.contains(word) for word in {row.surface for row in knowledge.entries})
    print(json.dumps(stats, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
