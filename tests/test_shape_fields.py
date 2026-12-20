"""Every model class the SDK publishes is a model of crawler-v3's own shape files, the ones api.virev.ai answers from
(apps/api-portal/src/lib/crawler-shapes/*.json), and reads only JSON keys that model has. 0.3.0 typed /v2 answers as the
/v1 models (Profile, Post), so most typed attributes read None on the network-shaped answers (#1128 p888).
SDK_TYPES=<folder that holds virev/> runs the check on another build, such as the published 0.3.0 wheel unpacked. The
public repo has no shape files, so it skips there."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List

import pytest
from generate import ANSWERS, SNAPSHOT

ROOT = Path(__file__).resolve().parent.parent
SHAPES = ROOT.parent.parent / "apps" / "api-portal" / "src" / "lib" / "crawler-shapes"
# The answer's own envelope and the two parts that are not a network's object: the email finder and the AI profile.
OWN_MODELS = (
    "ApiError",
    "ErrorEnvelope",
    "V2Meta",
    "V2PartError",
    "V2Job",
    "ContactFindResult",
    "EnrichmentResponseData",
)
# The key each list item carries beside its model's fields (crawler-v3 jobs/item_key.py).
LIST_KEY = "key"
# Each model class with the JSON keys its attributes read, from a fresh interpreter so SDK_TYPES can name another build.
DUMP = """
import json, sys
from virev import _generated as g
from virev._models import Answer, Model
from virev._query import Subject
models, pages = {}, {}
for name, cls in vars(g).items():
    own = isinstance(cls, type) and cls.__module__ == g.__name__
    if own and issubclass(cls, Model) and not issubclass(cls, Answer):
        base = cls.__bases__[0]
        models[name] = {
            "keys": [field[0] for field in cls._fields.values()],
            "base": base.__name__ if base.__module__ == g.__name__ else None,
        }
    if isinstance(cls, Subject):
        for attr, (key, kind, item, paged) in cls.answer._parts.items():
            if paged and item is not None:
                pages[cls.path + " " + key] = item.__name__
json.dump({"models": models, "pages": pages}, sys.stdout)
"""


def sdk_models() -> dict[str, dict]:
    where = Path(os.environ["SDK_TYPES"]).resolve() if os.environ.get("SDK_TYPES") else ROOT / "src"
    answer = subprocess.run(
        [sys.executable, "-c", DUMP],
        env={**os.environ, "PYTHONPATH": str(where)},
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(answer.stdout)


def shape_models() -> dict[str, set[str]]:
    models: dict[str, set[str]] = {}
    for file in sorted(SHAPES.glob("*.json")):
        for name, schema in json.loads(file.read_text())["schemas"].items():
            models[name] = set(schema.get("properties", {}))
    return models


@pytest.mark.skipif(not SHAPES.is_dir(), reason="the shape files live in Virev's main repo")
def test_the_published_models_are_shape_models_with_only_their_fields() -> None:
    shapes = shape_models()
    built = sdk_models()
    models = built["models"]
    assert models
    wrong = []
    for name, model in sorted(models.items()):
        # An own model's nested objects are classes of their own, such as V2MetaPartsItem, and so are the job's.
        if name.startswith(("Job", *OWN_MODELS)):
            continue
        # A list item's class extends its shape model with the list's key; a single object has no list to be keyed in.
        shape, allowed = (model["base"], {LIST_KEY}) if model["base"] else (name, set())
        if shape not in shapes:
            wrong.append(f"{name} is no model of the shape files")
            continue
        wrong += [
            f"{name}.{key} is not a field of the shape model"
            for key in model["keys"]
            if key not in shapes[shape] | allowed
        ]
    for part, item in sorted(built["pages"].items()):
        if LIST_KEY not in models.get(item, {}).get("keys", []):
            wrong.append(f"{part} lists {item}, which has no {LIST_KEY}")
    assert wrong == []


def undeclared(value: Any, schema: Dict[str, Any], schemas: Dict[str, Any], at: str) -> List[str]:
    """The paths of `value` that `schema` never names: a key of an object whose schema lists its properties and takes
    no other key. An object with no `properties` is free, `allOf` merges, and `anyOf` or `oneOf` takes the branch that
    names the most of the value."""
    while "$ref" in schema:
        schema = schemas[schema["$ref"].rsplit("/", 1)[-1]]
    branches = schema.get("anyOf") or schema.get("oneOf")
    if branches:
        return min((undeclared(value, branch, schemas, at) for branch in branches), key=len)
    if isinstance(value, list):
        items = schema.get("items")
        return [path for item in value for path in undeclared(item, items, schemas, f"{at}[]")] if items else []
    if not isinstance(value, dict):
        return []
    parts = []
    for part in schema.get("allOf") or [schema]:
        while "$ref" in part:
            part = schemas[part["$ref"].rsplit("/", 1)[-1]]
        parts.append(part)
    properties = {key: sub for part in parts for key, sub in part.get("properties", {}).items()}
    extra = next((part["additionalProperties"] for part in parts if part.get("additionalProperties")), None)
    if not any("properties" in part for part in parts) and extra is None:
        return []
    found: List[str] = []
    for key, sub in value.items():
        if key in properties:
            found += undeclared(sub, properties[key], schemas, f"{at}.{key}")
        elif isinstance(extra, dict):
            found += undeclared(sub, extra, schemas, f"{at}.{key}")
        elif extra is not True:
            found.append(f"{at}.{key}")
    return sorted(set(found))


def test_every_field_of_a_recorded_answer_is_in_its_schema() -> None:
    """A field the API answers but the snapshot leaves out has no attribute in either SDK, such as `meta.parts[].source`
    and a list's `total` before 0.4.0's snapshot named them."""
    snapshot = json.loads(SNAPSHOT.read_text())
    schemas = snapshot["components"]["schemas"]
    wrong = []
    for name, fixture in sorted(json.loads(ANSWERS.read_text()).items()):
        path = name.split(":")[-1]
        schema = snapshot["paths"][path]["get"]["responses"]["200"]["content"]["application/json"]["schema"]
        wrong += [f"{name} {field}" for field in undeclared(fixture["answer"], schema, schemas, "")]
    assert wrong == []
