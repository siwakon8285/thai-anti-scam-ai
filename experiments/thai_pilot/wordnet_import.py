"""Verify the local Thai WordNet source and emit aggregate inventory."""

import argparse
import json
from pathlib import Path

from .wordnet import NOTICE, SOURCE, verified_wordnet


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, epilog=f"License notice: {NOTICE}")
    parser.add_argument("source", type=Path, nargs="?", default=SOURCE)
    args = parser.parse_args(argv)
    try:
        result = verified_wordnet(args.source)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(2, f"Thai WordNet verification failed: {error}\n")
    index = result.snapshot
    print(json.dumps(dict(records=result.records, rejected=result.rejected, duplicates=result.duplicates,
                          words=len(index.words), senses=index.sense_count, synsets=index.synset_count,
                          explicit_relations=0, index_sha256=index.digest()), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
