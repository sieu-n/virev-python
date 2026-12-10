"""Generate src/virev/_generated.py from the v2 OpenAPI document.

python scripts/generate.py                  fetch VIREV_OPENAPI_URL, trim it into openapi.json, regenerate
python scripts/generate.py --from-snapshot  regenerate from the committed openapi.json
python scripts/generate.py --check          exit 1 when _generated.py differs from a fresh, ruff-formatted generation
"""

from __future__ import annotations

import json
import keyword
import os
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SNAPSHOT = ROOT / "openapi.json"
OUTPUT = ROOT / "src" / "virev" / "_generated.py"
DEFAULT_URL = "https://staging-api.virev.ai/openapi.json"
JOB_PATHS = ("/v1/jobs/{job_id}", "/v1/jobs/{job_id}/results", "/v1/jobs/{job_id}/cancel")
METHODS = ("get", "post", "put", "patch", "delete")
NON_SCHEMA_KEYS = {"description", "example", "examples", "x-disabled"}


def surface_paths(doc: dict) -> list[str]:
    """The select platforms' /v2/<platform>/<endpoint> paths and the job paths; /v2/raw, /v2/batch and /v2/track are not
    in the SDK yet."""
    wrapped = [p for p in doc["paths"] if re.fullmatch(r"/v2/[a-z_]+/[a-z_]+", p)]
    return wrapped + [p for p in JOB_PATHS if p in doc["paths"]]


def trim(doc: dict) -> dict:
    paths = {p: doc["paths"][p] for p in surface_paths(doc)}
    components = doc.get("components", {})
    wanted: dict[str, set[str]] = {}

    def visit(node: object) -> None:
        if isinstance(node, dict):
            ref = node.get("$ref")
            if isinstance(ref, str) and ref.startswith("#/components/"):
                _, _, section, name = ref.split("/", 3)
                if name not in wanted.setdefault(section, set()):
                    wanted[section].add(name)
                    visit(components[section][name])
            for value in node.values():
                visit(value)
        elif isinstance(node, list):
            for value in node:
                visit(value)

    visit(paths)
    for response in [r for op in operations(paths) for r in op.get("responses", {}).values()] + list(
        components.get("responses", {}).values()
    ):
        for media in response.get("content", {}).values():
            media.pop("example", None)
            media.pop("examples", None)
    trimmed = {
        section: {n: s for n, s in components[section].items() if n in names} for section, names in wanted.items()
    }
    if "securitySchemes" in components:
        trimmed["securitySchemes"] = components["securitySchemes"]
    out = {k: doc[k] for k in ("openapi", "info", "servers") if k in doc}
    out["paths"] = paths
    out["components"] = {k: trimmed[k] for k in components if k in trimmed}
    return out


def operations(paths: dict) -> list[dict]:
    return [item[m] for item in paths.values() for m in METHODS if m in item]


def pascal(*parts: str) -> str:
    return "".join(w[:1].upper() + w[1:] for p in parts for w in re.split(r"[^0-9A-Za-z]+", p) if w)


def py_name(name: str) -> str:
    name = re.sub(r"\W", "_", name)
    return name + "_" if keyword.iskeyword(name) else name


def docstring(text: str, indent: str) -> list[str]:
    text = text.strip().replace("\\", "\\\\").replace('"""', '\\"\\"\\"')
    lines = text.splitlines() or [""]
    if len(lines) == 1:
        return [f'{indent}"""{lines[0]}"""']
    return [f'{indent}"""{lines[0]}'] + [f"{indent}{line}".rstrip() for line in lines[1:]] + [f'{indent}"""']


class Types:
    def __init__(self, doc: dict) -> None:
        self.doc = doc
        self.blocks: list[str] = []
        self.by_shape: dict[tuple[str, str], str] = {}
        self.taken: set[str] = set()
        self.scope = ""

    def ref(self, ref: str) -> str:
        name = ref.rsplit("/", 1)[1]
        if name not in self.taken:
            self.taken.add(name)
            schema = self.doc["components"]["schemas"][name]
            if schema.get("type", "object") == "object" and schema.get("properties"):
                self.typed_dict(name, schema)
            else:
                self.blocks.append(f"{name} = {self.expr(schema, name)}\n")
        return name

    def expr(self, s: dict, hint: str) -> str:
        t = self.base(s, hint)
        return f"Optional[{t}]" if s.get("nullable") and t != "Any" else t

    def base(self, s: dict, hint: str) -> str:
        if "$ref" in s:
            return self.ref(s["$ref"])
        for key in ("anyOf", "oneOf"):
            if key in s:
                members = [
                    self.expr(m, hint + ("Raw" * min(i, 1)) + (str(i) if i > 1 else "")) for i, m in enumerate(s[key])
                ]
                members = list(dict.fromkeys(members))
                return members[0] if len(members) == 1 else f"Union[{', '.join(members)}]"
        if "allOf" in s:
            if len(s["allOf"]) == 1:
                return self.expr(s["allOf"][0], hint)
            return "Dict[str, Any]"
        t = s.get("type")
        if "enum" in s and t in ("string", "integer", None):
            literal = f"Literal[{', '.join(json.dumps(v) for v in s['enum'] if v is not None)}]"
            return f"Optional[{literal}]" if None in s["enum"] and not s.get("nullable") else literal
        if t == "string":
            return "str"
        if t == "integer":
            return "int"
        if t == "number":
            return "float"
        if t == "boolean":
            return "bool"
        if t == "array":
            return f"List[{self.expr(s.get('items', {}), hint + 'Item')}]"
        if t == "object" or "properties" in s:
            if not s.get("properties"):
                extra = s.get("additionalProperties")
                value = self.expr(extra, hint + "Value") if isinstance(extra, dict) else "Any"
                return f"Dict[str, {value}]"
            shape = json.dumps(strip(s), sort_keys=True)
            known = self.by_shape.get(("jobs", shape)) or self.by_shape.get((self.scope, shape))
            if known:
                return known
            name = hint
            while name in self.taken:
                name += "_"
            self.taken.add(name)
            self.by_shape[(self.scope, shape)] = name
            self.typed_dict(name, s)
            return name
        return "Any"

    def typed_dict(self, name: str, s: dict) -> None:
        required = set(s.get("required", []))
        fields = [(k, self.expr(v, name + pascal(k)), k in required) for k, v in s["properties"].items()]
        must = [f for f in fields if f[2]]
        may = [f for f in fields if not f[2]]
        lines = []
        if must and may:
            lines.append(f"class _{name}Required(TypedDict):")
            lines += [f"    {k}: {t}" for k, t, _ in must]
            lines += ["", "", f"class {name}(_{name}Required, total=False):"]
            lines += [f"    {k}: {t}" for k, t, _ in may]
        else:
            lines.append(f"class {name}(TypedDict{'' if must else ', total=False'}):")
            lines += [f"    {k}: {t}" for k, t, _ in fields]
        self.blocks.append("\n".join(lines) + "\n")


def strip(node: object) -> object:
    if isinstance(node, dict):
        return {k: strip(v) for k, v in node.items() if k not in NON_SCHEMA_KEYS}
    if isinstance(node, list):
        return [strip(v) for v in node]
    return node


def json_schema(response: dict, doc: dict) -> dict | None:
    while "$ref" in response:
        response = doc["components"]["responses"][response["$ref"].rsplit("/", 1)[1]]
    return response.get("content", {}).get("application/json", {}).get("schema")


def param_type(types: Types, p: dict, hint: str) -> str:
    return types.expr({k: v for k, v in p.get("schema", {}).items() if k != "nullable"}, hint)


def paged_parts(path: str, op: dict, doc: dict) -> list[str]:
    """The parts of a v2 subject's `data` that answer a list with `next_cursor`, such as `posts` and `followers`."""
    if not path.startswith("/v2/") or not any(p["name"] == "cursor" for p in op.get("parameters", [])):
        return []
    data = json_schema(op["responses"]["200"], doc)["properties"]["data"]

    def lists(schema: dict) -> bool:
        shapes = [schema, *schema.get("anyOf", []), *schema.get("oneOf", [])]
        return any("next_cursor" in s.get("properties", {}) for s in shapes)

    return [part for part, schema in data.get("properties", {}).items() if lists(schema)]


def render(doc: dict) -> str:
    types = Types(doc)
    namespaces: dict[str, list[str]] = {}
    titles: dict[str, str] = {}
    order = [p for p in JOB_PATHS if p in doc["paths"]] + [p for p in doc["paths"] if p not in JOB_PATHS]
    for path in order:
        segments = path.strip("/").split("/")
        namespace = segments[1]
        tail = [s for s in segments[2:] if not s.startswith("{")]
        for method in METHODS:
            op = doc["paths"][path].get(method)
            if not op:
                continue
            name = tail[-1] if tail else method
            title = "Job" if namespace == "jobs" else pascal(op.get("tags", [namespace])[0].removesuffix(" API"))
            titles[namespace] = title + "s" * (namespace == "jobs")
            types.scope = namespace
            hint = pascal(title, *tail)
            namespaces.setdefault(namespace, []).extend(method_lines(types, doc, path, method, op, name, hint))

    out = [
        "# Generated by scripts/generate.py from openapi.json. Do not edit.",
        "from __future__ import annotations",
        "",
        "from typing import TYPE_CHECKING, Any, Dict, Iterator, List, Literal, Optional, TypedDict, Union",
        "from urllib.parse import quote",
        "",
        "if TYPE_CHECKING:",
        "    from ._client import Virev",
        "",
        "",
    ]
    exported = sorted(
        n for block in types.blocks for n in re.findall(r"^(?:class )?([A-Za-z]\w*)\b(?:\(| =)", block, re.M)
    )
    out += ["__all__ = ["] + [f'    "{n}",' for n in exported] + ["]", "", ""]
    out += [block + "\n" for block in types.blocks]
    for namespace, lines in namespaces.items():
        out += [
            f"class {titles[namespace]}:",
            "    def __init__(self, client: Virev) -> None:",
            "        self._client = client",
            "",
        ]
        out += lines
        out += [""]
    out += ["class Resources:", "    def __init__(self) -> None:"]
    out += [f"        self.{ns} = {titles[ns]}(self)  # type: ignore[arg-type]" for ns in namespaces]
    return "\n".join(out).rstrip() + "\n"


def method_lines(types: Types, doc: dict, path: str, method: str, op: dict, name: str, hint: str) -> list[str]:
    params = op.get("parameters", [])
    ok = [json_schema(r, doc) for code, r in op["responses"].items() if code.startswith("2")]
    returns = [types.expr(s, hint + ("Response" if i == 0 else "Accepted")) for i, s in enumerate(ok) if s]
    returns = list(dict.fromkeys(returns)) or ["Any"]
    paged = paged_parts(path, op, doc)

    def signature(skip: set[str]) -> str:
        args = ["self"]
        required = [p for p in params if p.get("required") and p["name"] not in skip]
        optional = [p for p in params if not p.get("required") and p["name"] not in skip]
        args += [f"{py_name(p['name'])}: {param_type(types, p, hint + pascal(p['name']))}" for p in required]
        if optional:
            args.append("*")
            args += [
                f"{py_name(p['name'])}: Optional[{param_type(types, p, hint + pascal(p['name']))}] = None"
                for p in optional
            ]
        return ", ".join(args)

    def call_args(skip: set[str]) -> tuple[str, str]:
        path_expr = path
        query = []
        for p in params:
            if p["name"] in skip:
                continue
            if p["in"] == "path":
                path_expr = path_expr.replace("{" + p["name"] + "}", "{quote(" + py_name(p["name"]) + ", safe='')}")
            else:
                query.append(f'"{p["name"]}": {py_name(p["name"])}')
        prefix = "f" if path_expr != path else ""
        return f'{prefix}"{path_expr}"', "{" + ", ".join(query) + "}"

    doc_lines = [op.get("summary", ""), "", op.get("description", "")]
    documented = [p for p in params if p.get("description")]
    if documented:
        doc_lines += ["", "Args:"] + [
            f"    {py_name(p['name'])}: {' '.join(p['description'].split())}" for p in documented
        ]
    ret = returns[0] if len(returns) == 1 else f"Union[{', '.join(returns)}]"
    path_expr, query = call_args(set())
    lines = [f"    def {name}({signature(set())}) -> {ret}:"]
    lines += docstring("\n".join(doc_lines), "        ")
    lines += [f'        return self._client._call("{method.upper()}", {path_expr}, {query})', ""]
    if paged:
        skip = {"include", "cursor"}
        path_expr, query = call_args(skip)
        include = "include: str"
        args = signature(skip).split(", ")
        at = args.index("*") if "*" in args else len(args)
        args.insert(at, include)
        query = '{"include": include, ' + query[1:] if query != "{}" else '{"include": include}'
        lines += [f"    def {name}_items({', '.join(args)}) -> Iterator[Dict[str, Any]]:"]
        lines += docstring(
            f"Yield each item of one list part of `{name}`, named in `include` with or without a count per call, such"
            f' as "{paged[0]}" or "{paged[0]}:200" ({", ".join(paged)}), one at a time across calls that follow its'
            " `next_cursor` until `has_more` is false. A count past what one call answers runs as a crawl job, which"
            " raises; read it with `jobs.results`.",
            "        ",
        )
        lines += [f"        return self._client._items({path_expr}, {query})", ""]
    return lines


def generate(doc: dict) -> str:
    """_generated.py as rendered from `doc`, formatted by the package's ruff, the bytes commit.mjs leaves on disk."""
    return subprocess.run(
        ["uv", "run", "--frozen", "--project", str(ROOT), "ruff", "format", "--stdin-filename", str(OUTPUT), "-"],
        input=render(doc),
        capture_output=True,
        text=True,
        check=True,
        cwd=ROOT,
    ).stdout


def main(argv: list[str]) -> int:
    if "--check" in argv:
        fresh = generate(json.loads(SNAPSHOT.read_text()))
        if OUTPUT.read_text() != fresh:
            print(
                f"{OUTPUT.relative_to(ROOT)} differs from openapi.json; run scripts/generate.py --from-snapshot",
                file=sys.stderr,
            )
            return 1
        return 0
    if "--from-snapshot" not in argv:
        url = os.environ.get("VIREV_OPENAPI_URL", DEFAULT_URL)
        with urllib.request.urlopen(url) as response:
            doc = trim(json.load(response))
        SNAPSHOT.write_text(json.dumps(doc, indent="\t", ensure_ascii=False) + "\n")
    OUTPUT.write_text(generate(json.loads(SNAPSHOT.read_text())))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
