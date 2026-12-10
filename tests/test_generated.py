from __future__ import annotations

import inspect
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
        if isinstance(value, type) and issubclass(value, dict):
            typing.get_type_hints(value)


def test_every_v2_subject_has_a_method_with_its_parameters():
    doc = json.loads((ROOT / "openapi.json").read_text())
    api = virev.Virev(api_key="kb_live_test")
    v2 = [p for p in doc["paths"] if p.startswith("/v2/")]
    assert v2
    for path in v2:
        _, _, platform, subject = path.split("/")
        method = getattr(getattr(api, platform), subject)
        wanted = {p["name"] for p in doc["paths"][path]["get"]["parameters"]}
        assert set(inspect.signature(method).parameters) == wanted, path
