from __future__ import annotations

import json
import typing
from pathlib import Path

import generate

import virev

ROOT = Path(__file__).resolve().parent.parent


def test_generated_code_matches_the_snapshot():
    fresh = generate.generate(json.loads((ROOT / "openapi.json").read_text()))
    assert (ROOT / "src" / "virev" / "_generated.py").read_text() == fresh, (
        "run: python scripts/generate.py --from-snapshot"
    )


def test_every_generated_type_names_only_defined_types():
    """12-06: a nullable enum generated Literal[..., null], a name Python does not define."""
    for name in virev._generated.__all__:
        value = getattr(virev._generated, name)
        if isinstance(value, type) and issubclass(value, virev.Model):
            typing.get_type_hints(value)


def test_every_typed_field_reads_a_key_of_its_schema():
    doc = json.loads((ROOT / "openapi.json").read_text())
    for name, schema in doc["components"]["schemas"].items():
        cls = getattr(virev._generated, name, None)
        if isinstance(cls, type) and issubclass(cls, virev.Model):
            keys = {key for key, _, _ in cls._fields.values()}
            assert set(schema.get("properties", {})) <= keys, name
