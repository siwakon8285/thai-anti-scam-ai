"""Validate a reviewed lexical supplement and optionally emit normalized JSONL."""

import argparse
import json
from pathlib import Path
import sys

from .knowledge import load_knowledge
from .knowledge_r17 import pragmatic_knowledge


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--emit", action="store_true", help="Print normalized supplement JSONL after validation")
    args = parser.parse_args(argv)
    try:
        snapshot = load_knowledge(args.path, base=pragmatic_knowledge())
    except (OSError, ValueError) as error:
        reason = str(error) if isinstance(error, ValueError) and not isinstance(error, UnicodeError) else "cannot_read_utf8"
        parser.exit(2, f"ทรัพยากรคำศัพท์ไม่ผ่านการตรวจ ({reason})\n")
    supplement = snapshot.resources[-1]
    if args.emit:
        sys.stdout.writelines(supplement.iter_jsonl())
    else:
        print(json.dumps({"version": supplement.version, "supplement_forms": len(supplement.forms),
                          "snapshot_forms": len(snapshot.entries), "snapshot_sha256": snapshot.digest},
                         sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
