"""Validate the pinned local Princeton noun graph and audit Thai alignment."""

import json

from .noun_graph import NOTICE, bundled_noun_graph
from .wordnet import SOURCE, bundled_wordnet, synset_id


def alignment(graph):
    raw = {line.split("\t", 1)[0] for line in SOURCE.read_text(encoding="utf-8").splitlines()
           if line and not line.startswith("#")}
    filtered = set(bundled_wordnet().synsets)
    stats = {}
    for pos in ("n", "v", "a", "r"):
        before = {offset for offset in raw if offset.endswith("-" + pos)}
        after = {offset for offset in filtered if offset.endswith("-" + pos)}
        matches = sum(graph.index(synset_id(offset)) is not None for offset in after)
        stats[pos] = dict(raw=len(before), filtered=len(after), quarantined=len(before - after),
                          matched=matches, unmatched=len(after)-matches if pos == "n" else 0,
                          excluded_by_pos=len(after) if pos != "n" else 0)
    return stats


def main():
    graph = bundled_noun_graph()
    counts = graph.relation_counts
    print(json.dumps(dict(nodes=len(graph.offsets), relations=counts, imported=sum(counts.values()),
                          skipped_lexical=graph.skipped_lexical, skipped_semantic=graph.skipped_semantic,
                          alignment=alignment(graph), index_sha256=graph.digest(),
                          packed_bytes=graph.packed_bytes, notice=str(NOTICE.name)), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
