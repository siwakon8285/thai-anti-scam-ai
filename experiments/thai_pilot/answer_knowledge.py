"""Small, scoped answer examples independent of lexical and graph knowledge."""

from functools import lru_cache
import json
from pathlib import Path
from types import MappingProxyType

from .knowledge import _load_object


ANSWER_RESOURCE = Path(__file__).with_name("answer_knowledge_r17.json")


@lru_cache(maxsize=1)
def reviewed_examples():
    with ANSWER_RESOURCE.open(encoding="utf-8") as stream:
        data = json.load(stream, object_pairs_hook=_load_object)
    if (data["schema"], data["version"], data["source"]) != (
        "thai-pilot-answer-examples.1", "project.r17", "PROJECT_REVIEWED_STARTER_OPTIONS"
    ):
        raise ValueError("invalid_answer_resource")
    records = {}
    for row in data["records"]:
        if set(row) != {"goal", "concept", "role", "scope", "options"}:
            raise ValueError("invalid_answer_record")
        key = row["goal"], row["concept"], row["role"], row["scope"]
        if (key in records or not all(type(value) is str and value for value in key)
                or type(row["options"]) is not list or not row["options"]
                or any(type(item) is not str or not item.strip() for item in row["options"])):
            raise ValueError("invalid_answer_options")
        records[key] = tuple(row["options"])
    return data["source"], MappingProxyType(records)
