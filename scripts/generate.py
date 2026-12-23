"""Generate src/virev/_generated.py from the v2 OpenAPI document.

python scripts/generate.py                  fetch VIREV_OPENAPI_URL, trim it into openapi.json, regenerate
python scripts/generate.py --from-snapshot  regenerate from the committed openapi.json

git ignores _generated.py, so tests/conftest.py and every build or release run --from-snapshot first.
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
# Virev's main repo keeps one openapi.json and one answers.json for both SDKs in packages/virev-sdk-shared, and its
# scripts/repo/sdk-release.mjs copies them to openapi.json and tests/fixtures/answers.json of the public repo.
SHARED = ROOT.parent / "virev-sdk-shared"
SNAPSHOT = SHARED / "openapi.json" if SHARED.is_dir() else ROOT / "openapi.json"
# Real answers of every subject, recorded on staging and prod, which tests/test_answers.py replays.
ANSWERS = SHARED / "answers.json" if SHARED.is_dir() else ROOT / "tests" / "fixtures" / "answers.json"
OUTPUT = ROOT / "src" / "virev" / "_generated.py"
DEFAULT_URL = "https://api.virev.ai/openapi.json"
CATALOG = "src/lib/v2/catalog.ts"
JOB_PATHS = ("/v1/jobs/{job_id}", "/v1/jobs/{job_id}/results", "/v1/jobs/{job_id}/cancel")
METHODS = ("get", "post", "put", "patch", "delete")
# The argument beside `callback_url` that a method sends as a header, never in its URL, which request logs keep. The JS
# generator offers the same one.
CALLBACK_AUTHORIZATION = "callback_authorization"
CALLBACK_AUTHORIZATION_HEADER = "Callback-Authorization"
CALLBACK_AUTHORIZATION_DOC = (
    "The `Authorization` header of the POST to `callback_url`, such as `Bearer <your secret>`. The client sends it in"
    " the `Callback-Authorization` header, never in the URL."
)
NON_SCHEMA_KEYS = {"description", "example", "examples", "x-disabled"}


def surface_paths(doc: dict) -> list[str]:
    """The select platforms' /v2/<platform>/<endpoint> paths, which the v2 catalog defines, and the job paths; /v2/raw,
    /v2/batch, /v2/track, /v2/datasets and /v2/search are not in the SDK yet."""
    wrapped = [
        p
        for p, item in doc["paths"].items()
        if re.fullmatch(r"/v2/[a-z_]+/[a-z_]+", p) and item.get("get", {}).get("x-definition") == CATALOG
    ]
    return wrapped + [p for p in JOB_PATHS if p in doc["paths"]]


def takes_callback_authorization(path: str, op: dict) -> bool:
    """Whether the operation takes the Callback-Authorization header, so the SDK offers it only where the API lists it.
    A header the SDK has no argument for stops the build, because a trimmed snapshot shows it nowhere else."""
    other = [h for h in op.get("x-headers", []) if h != CALLBACK_AUTHORIZATION_HEADER]
    if other:
        raise SystemExit(f"{path}: the SDK has no argument for the header {', '.join(other)}")
    return bool(op.get("x-headers"))


def trim(doc: dict) -> dict:
    """The SDK's part of the full document. It moves header inputs, such as `Callback-Authorization`, out of the
    parameters into the names in `x-headers`, because a method sends each parameter in the query, where a secret would
    land in request logs."""
    paths = {p: doc["paths"][p] for p in surface_paths(doc)}
    for op in operations(paths):
        if "parameters" in op:
            headers = [p["name"] for p in op["parameters"] if p["in"] == "header"]
            op["parameters"] = [p for p in op["parameters"] if p["in"] != "header"]
            if headers:
                op["x-headers"] = headers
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
    trimmed = {section: {n: components[section][n] for n in sorted(names)} for section, names in wanted.items()}
    if "securitySchemes" in components:
        trimmed["securitySchemes"] = components["securitySchemes"]
    for target in [r for op in operations(paths) for r in op.get("responses", {}).values()] + [
        t for section in trimmed.values() for t in section.values()
    ]:
        for media in target.get("content", {}).values():
            media.pop("example", None)
            media.pop("examples", None)
    # The document's own section order with names sorted, as the JS generator writes it, so either one writes the same
    # snapshot.
    out = {k: doc[k] for k in ("openapi", "info")}
    out["paths"] = paths
    out["components"] = {k: trimmed[k] for k in components if k in trimmed}
    out["tags"] = doc.get("tags", [])
    out["x-tagGroups"] = doc.get("x-tagGroups", [])
    out["x-endpoints"] = endpoint_index(doc)
    return out


SECRET_NAME = re.compile(r"(^|_)(key|token|secret|password|pwd|auth|credential|signature|sig|dsn)(_|$)", re.I)


def placeholders(value: object) -> object:
    """The example with each value named like a key or token, such as `client_token`, replaced by `<client_token>`, so
    the release's secret scan passes the docs that print it. The JS generator does the same."""
    if isinstance(value, dict):
        return {
            k: f"<{k}>" if SECRET_NAME.search(k) and isinstance(v, str) else placeholders(v) for k, v in value.items()
        }
    if isinstance(value, list):
        return [placeholders(v) for v in value]
    return value


def request_example(op: dict) -> object:
    """The JSON body example of a POST, from its `example` or its first `examples` entry."""
    media = op.get("requestBody", {}).get("content", {}).get("application/json", {})
    if "example" in media:
        return media["example"]
    first = next(iter(media.get("examples", {}).values()), None)
    return first.get("value") if first else None


def endpoint_index(doc: dict) -> list[dict]:
    """One short entry per operation of the whole API, which scripts/repo/sdk-docs.mjs in the main repo turns into the
    docs' endpoint tables. The JS generator writes the same list."""
    index = []
    for path, item in doc["paths"].items():
        for method in METHODS:
            op = item.get(method)
            if not op or op.get("deprecated"):
                continue
            entry = {
                "method": method.upper(),
                "path": path,
                "tag": (op.get("tags") or [""])[0],
                "summary": op.get("summary"),
                "useCase": op.get("x-use-case"),
                "cost": op.get("x-dashboard-cost"),
                "example": placeholders(op.get("x-example-query")),
                "body": placeholders(request_example(op)),
            }
            index.append({k: v for k, v in entry.items() if v is not None})
    return index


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


# Attribute names a Model keeps for itself: the Mapping methods that read its JSON, and its own two readers.
RESERVED = {"items", "keys", "values", "get", "to_dict", "to_pandas"}
# The attributes every subject answer has beside its parts (virev._models.Answer).
ANSWER_OWN = {"meta", "errors", "crawl_jobs", "cost", "balance", "request_id", "data"} | RESERVED
PLAIN, MODEL, MODELS = "PLAIN", "MODEL", "MODELS"


def attr_name(key: str) -> str:
    name = py_name(key)
    if not name.isidentifier() or name[0].isdigit():
        name = "f_" + name
    return name + "_" if name in RESERVED else name


class Field:
    def __init__(self, attr: str, key: str, ann: str, kind: str, cls: str | None, doc: str) -> None:
        self.attr, self.key, self.ann, self.kind, self.cls, self.doc = attr, key, ann, kind, cls, doc


class Models:
    """The Model classes of every object the trimmed document's answers hold, named by their component, or by where
    they sit for an inline object, rendered once all are known because an `allOf` list item adds fields to its base."""

    def __init__(self, doc: dict, list_keys: set[str]) -> None:
        self.doc = doc
        self.list_keys = list_keys
        self.classes: dict[str, list[Field]] = {}
        self.docs: dict[str, str] = {}
        self.renamed: dict[str, dict[str, str]] = {}
        self.by_shape: dict[str, str] = {}
        # A list item's class by the class it extends, for a list whose items add fields to their model.
        self.bases: dict[str, str] = {}

    def ref(self, ref: str) -> tuple[str, str, str | None]:
        name = ref.rsplit("/", 1)[1]
        schema = self.doc["components"]["schemas"][name]
        if not (schema.get("type", "object") == "object" and schema.get("properties")):
            return self.expr(schema, name)
        if name not in self.classes:
            self.model(name, schema)
        return name, MODEL, name

    def expr(self, s: dict, hint: str) -> tuple[str, str, str | None]:
        ann, kind, cls = self.base(s, hint)
        nullable = s.get("nullable") or any(m.get("type") == "null" for m in s.get("anyOf", []))
        return (f"Optional[{ann}]" if nullable and ann != "Any" and not ann.startswith("Optional[") else ann), kind, cls

    def base(self, s: dict, hint: str) -> tuple[str, str, str | None]:
        if "$ref" in s:
            return self.ref(s["$ref"])
        for key in ("anyOf", "oneOf"):
            if key in s:
                typed = [m for m in s[key] if not free_object(m) and m.get("type") != "null"]
                if len(typed) == 1:
                    return self.base(typed[0], hint)
                members = list(dict.fromkeys(self.expr(m, f"{hint}{i or ''}")[0] for i, m in enumerate(typed)))
                return (members[0] if len(members) == 1 else f"Union[{', '.join(members)}]"), PLAIN, None
        if "allOf" in s:
            if len(s["allOf"]) == 1:
                return self.expr(s["allOf"][0], hint)
            refs = [m for m in s["allOf"] if "$ref" in m]
            inline = [m for m in s["allOf"] if "$ref" not in m and m.get("properties")]
            if len(refs) == 1 and len(refs) + len(inline) == len(s["allOf"]):
                ann, kind, cls = self.ref(refs[0]["$ref"])
                if cls and inline:
                    item = self.item(cls, inline)
                    return item, kind, item
                return ann, kind, cls
            return "Dict[str, Any]", PLAIN, None
        t = s.get("type")
        # An enum of nulls alone, as /openapi.json wrote the AI columns before f1c014f6d1, types as its plain type.
        if "enum" in s and t in ("string", "integer", None) and any(v is not None for v in s["enum"]):
            values = [v for v in s["enum"] if v is not None]
            literal = f"Literal[{', '.join(json.dumps(v) for v in values)}]"
            return (f"Optional[{literal}]" if None in s["enum"] else literal), PLAIN, None
        if t == "string":
            return "str", PLAIN, None
        if t == "integer":
            return "int", PLAIN, None
        if t == "number":
            return "float", PLAIN, None
        if t == "boolean":
            return "bool", PLAIN, None
        if t == "array":
            ann, kind, cls = self.expr(s.get("items", {}), hint + "Item")
            if kind == MODEL:
                return f"List[{ann}]", MODELS, cls
            return f"List[{ann}]", PLAIN, None
        if t == "object" or "properties" in s:
            if not s.get("properties"):
                return "Dict[str, Any]", PLAIN, None
            shape = json.dumps(strip(s), sort_keys=True)
            known = self.by_shape.get(shape)
            if known:
                return known, MODEL, known
            name = hint
            while name in self.classes or name in self.doc["components"]["schemas"]:
                name += "_"
            self.by_shape[shape] = name
            self.model(name, s)
            return name, MODEL, name
        return "Any", PLAIN, None

    def item(self, base: str, inline: list[dict]) -> str:
        """The class of a list item: its base model with the fields the item adds, so the base model, which also types
        a single object, never promises them."""
        shape = json.dumps([base, strip(inline)], sort_keys=True)
        known = self.by_shape.get(shape)
        if known:
            return known
        name = f"{base}Item"
        while name in self.classes or name in self.doc["components"]["schemas"]:
            name += "_"
        self.by_shape[shape] = name
        self.bases[name] = base
        self.classes[name] = []
        self.docs[name] = f"One {base} of a list, with the list's own fields."
        for extra in inline:
            self.add_fields(name, extra, optional=False)
        return name

    def model(self, name: str, s: dict) -> None:
        self.classes[name] = []
        self.docs[name] = s.get("description", "")
        self.add_fields(name, s, optional=False)

    def add_fields(self, name: str, s: dict, optional: bool) -> None:
        fields = self.classes[name]
        taken = {f.key for f in fields}
        required = set(s.get("required", [])) if not optional else set()
        for key, prop in s.get("properties", {}).items():
            if key in taken:
                continue
            ann, kind, cls = self.expr(prop, name + pascal(key))
            attr = attr_name(key)
            doc = prop.get("description", "")
            if key in self.list_keys and ann.removeprefix("Optional[").rstrip("]") == "int":
                attr = f"{key}_count"
                self.renamed.setdefault(name, {})[key] = attr
                doc = f"{doc} JSON key `{key}`; the `{key}` list is the answer's own `{key}` part.".strip()
            if key not in required and not ann.startswith("Optional[") and ann != "Any":
                ann = f"Optional[{ann}]"
            fields.append(Field(attr, key, ann, kind, cls, doc))
            taken.add(key)

    def render(self) -> list[str]:
        out = []
        for name, fields in self.classes.items():
            out += model_class(name, self.bases.get(name, "Model"), self.docs[name], fields)
        return out


def strip(node: object) -> object:
    if isinstance(node, dict):
        return {k: strip(v) for k, v in node.items() if k not in NON_SCHEMA_KEYS}
    if isinstance(node, list):
        return [strip(v) for v in node]
    return node


def free_object(s: dict) -> bool:
    return s.get("type") == "object" and not s.get("properties") and "$ref" not in s


def overloads(name: str, args: list[str], plain: str, variants: tuple[str, ...] | None) -> list[str]:
    """The typed forms of a subject method that takes `raw`: no raw and no `include` answers `plain`, `raw=True` its raw
    answer, and a `raw` list or an `include` string, which may name any part `:raw`, its mixed answer."""
    if not variants:
        return []

    def form(raw: str, include: str) -> list[str]:
        out = []
        for arg in args:
            if arg.startswith("raw:"):
                arg = raw
            elif arg.startswith("include:"):
                arg = include
            out.append(arg)
        return out

    raw_form, mixed = variants
    shapes = [
        (form("raw: Literal[False, None] = None", "include: None = None"), plain),
        (form("raw: Literal[True]", "include: None = None"), raw_form),
        (args, mixed),
    ]
    out = []
    for shape, ret in shapes:
        out += ["    @overload", f"    def {name}({', '.join(shape)}) -> {ret}: ..."]
    return out


def model_class(name: str, base: str, doc: str, fields: list[Field]) -> list[str]:
    lines = [f"class {name}({base}):"]
    if doc:
        lines += docstring(doc, "    ")
    for f in fields:
        lines.append(f"    {f.attr}: {f.ann}")
        if f.doc:
            lines += docstring(" ".join(f.doc.split()), "    ")
    if len(lines) == 1:
        lines.append("    pass")
    return lines + ["", ""]


def _raw_field(f: Field, paged: bool, mixed: bool) -> Field:
    """A part as a read with `raw` may answer it: the platform's own JSON object, or for a list a Page of the network's
    own pages; with `mixed`, either that or the part's own type."""
    raw = "Page[Dict[str, Any]]" if paged else "Dict[str, Any]"
    own = f.ann.removeprefix("Optional[").removesuffix("]") if f.ann.startswith("Optional[") else f.ann
    ann = f"Union[{own}, {raw}, None]" if mixed else f"Optional[{raw}]"
    return Field(f.attr, f.key, ann, f.kind, f.cls, f.doc)


def fields_table(fields: list[Field]) -> str:
    rows = [f'"{f.attr}": ("{f.key}", {f.kind}, {f.cls or "None"})' for f in fields]
    return "{" + ", ".join(rows) + "}"


def json_schema(response: dict, doc: dict) -> dict | None:
    while "$ref" in response:
        response = doc["components"]["responses"][response["$ref"].rsplit("/", 1)[1]]
    return response.get("content", {}).get("application/json", {}).get("schema")


def part_docs(op: dict) -> dict[str, str]:
    """Each part's line in the `include` description, such as "- `posts` Posts: ...", for the method's docstring."""
    include = next((p for p in op.get("parameters", []) if p["name"] == "include"), {})
    found = re.findall(r"^- `([a-z_]+)` (.+)$", include.get("description", ""), re.M)
    return {key: text for key, text in found}


def is_list(schema: dict) -> bool:
    shapes = [schema, *schema.get("anyOf", []), *schema.get("oneOf", [])]
    return any("next_cursor" in s.get("properties", {}) and "items" in s.get("properties", {}) for s in shapes)


def list_items(schema: dict) -> dict:
    shapes = [schema, *schema.get("anyOf", []), *schema.get("oneOf", [])]
    shape = next(s for s in shapes if "next_cursor" in s.get("properties", {}))
    return shape["properties"]["items"].get("items", {})


class Render:
    def __init__(self, doc: dict) -> None:
        self.doc = doc
        subjects = [p for p in doc["paths"] if doc["paths"][p].get("get", {}).get("x-parts") is not None]
        list_keys = {part["key"] for p in subjects for part in doc["paths"][p]["get"]["x-parts"] if part.get("paged")}
        self.models = Models(doc, list_keys)
        self.answers: list[str] = []
        self.answer_names: list[str] = []
        # an answer class -> its raw=True and its mixed answer classes, for a subject with a part that has a raw form
        self.variants: dict[str, tuple[str, str]] = {}
        self.tables: list[str] = []
        self.specs: list[str] = []
        self.namespaces: dict[str, list[str]] = {}
        self.titles: dict[str, str] = {}

    def run(self) -> str:
        order = [p for p in JOB_PATHS if p in self.doc["paths"]] + [p for p in self.doc["paths"] if p not in JOB_PATHS]
        for path in order:
            segments = path.strip("/").split("/")
            namespace = segments[1]
            tail = [s for s in segments[2:] if not s.startswith("{")]
            for method in METHODS:
                op = self.doc["paths"][path].get(method)
                if not op:
                    continue
                name = tail[-1] if tail else method
                title = "Job" if namespace == "jobs" else pascal(op.get("tags", [namespace])[0].removesuffix(" API"))
                self.titles[namespace] = title + "s" * (namespace == "jobs")
                hint = pascal(title, *tail)
                if "x-parts" in op:
                    lines = self.subject(path, op, name, hint)
                else:
                    lines = self.plain(path, method, op, name, hint)
                self.namespaces.setdefault(namespace, []).extend(lines)
        return self.module()

    def answer_class(self, op: dict, hint: str) -> tuple[str, list[str], dict[str, str]]:
        """The subject's Answer class: one attribute per part, plus meta, errors and crawl_jobs. Returns its name, the
        `_parts` table and each list part's item class."""
        schema = json_schema(op["responses"]["200"], self.doc)
        name = hint + "Response"
        own = []
        props = schema.get("properties", {})
        for key, attr in (("meta", "meta"), ("errors", "errors"), ("jobs", "crawl_jobs")):
            if key in props:
                ann, kind, cls = self.models.expr(props[key], name + pascal(key))
                if not ann.startswith("Optional["):
                    ann = f"Optional[{ann}]" if key != "meta" else ann
                own.append(Field(attr, key, ann, kind, cls, props[key].get("description", "")))
        parts = []
        items: dict[str, str] = {}
        docs = part_docs(op)
        for key, prop in props["data"].get("properties", {}).items():
            attr = attr_name(key)
            if attr in ANSWER_OWN:
                raise SystemExit(f"{op['operationId']}: part {key} has the name of an answer attribute")
            if is_list(prop):
                ann, kind, cls = self.models.expr(list_items(prop), hint + pascal(key) + "Item")
                if kind != MODEL:
                    raise SystemExit(f"{op['operationId']}: list part {key} holds no objects")
                parts.append(Field(attr, key, f"Optional[Page[{cls}]]", kind, cls, docs.get(key, "")))
                items[key] = cls
            else:
                ann, kind, cls = self.models.expr(prop, hint + pascal(key))
                if not ann.startswith("Optional["):
                    ann = f"Optional[{ann}]"
                doc = docs.get(key) or prop.get("description", "")
                parts.append(Field(attr, key, ann, kind, cls, doc))
        summary = op.get("summary", "")
        raw_keys = {p["key"] for p in op.get("x-parts", []) if p.get("raw")}
        paged = set(items)
        rows = [f'"{f.attr}": ("{f.key}", {f.kind}, {f.cls or "None"}, {f.key in paged})' for f in parts]
        names = [name]
        if raw_keys:
            # A part read with `raw` is the platform's own JSON: a dict, or a Page of the network's own pages for a
            # list. The mixed answer, of `include` or a `raw` list, may hold either, and both other answers narrow it.
            mixed, raw = hint + "MixedResponse", hint + "RawResponse"
            self.answers += model_class(
                mixed,
                "Answer",
                f"{summary} answer, where a part read with `raw` is the platform's own JSON.",
                own + [_raw_field(f, f.key in paged, mixed=True) if f.key in raw_keys else f for f in parts],
            )
            self.answers += model_class(name, mixed, f"{summary} answer.", own + parts)
            self.answers += model_class(
                raw,
                mixed,
                f"{summary} answer with `raw=True`: each part that has a raw form is the platform's own JSON.",
                own + [_raw_field(f, f.key in paged, mixed=False) if f.key in raw_keys else f for f in parts],
            )
            names = [mixed, name, raw]
            self.variants[name] = (raw, mixed)
        else:
            self.answers += model_class(name, "Answer", f"{summary} answer.", own + parts)
        self.answer_names += names
        for each in names:
            self.tables += [
                f"{each}._fields = {fields_table(own)}",
                f"{each}._parts = {{{', '.join(rows)}}}",
            ]
        return name, [f.key for f in parts], items

    def subject(self, path: str, op: dict, name: str, hint: str) -> list[str]:
        answer, _, items = self.answer_class(op, hint)
        params = {p["name"]: p for p in op.get("parameters", [])}
        ids = [f["name"] for f in op["x-subject"]["fields"]]
        parts = op["x-parts"]
        include = params.get("include", {})
        defaults = [k for k in include.get("schema", {}).get("default", "").split(",") if k]
        spec = "_" + re.sub(r"(?<!^)(?=[A-Z])", "_", hint).upper()
        part_rows = []
        for part in parts:
            args = [json.dumps(part["key"])]
            for flag in ("paged", "raw", "cached"):
                if part.get(flag):
                    args.append(f"{flag}=True")
            if part.get("settings"):
                args.append(f"settings=({', '.join(json.dumps(s) for s in part['settings'])},)")
            for bound in ("since", "until"):
                if part.get(bound):
                    args.append(f"{bound}={json.dumps(part[bound])}")
            part_rows.append(f"Part({', '.join(args)})")
        variants = self.variants.get(answer)
        self.specs += [
            f"{spec}: Subject[{answer}] = Subject(",
            f"    {json.dumps(path)},",
            f"    {answer},",
            f"    ({', '.join(json.dumps(i) for i in ids)},),",
            f"    ({', '.join(part_rows)},),",
            f"    ({', '.join(json.dumps(d) for d in defaults)}{',' if defaults else ''}),",
            *([f"    raw_answer={variants[0]},", f"    mixed_answer={variants[1]},"] if variants else []),
            ")",
            "",
        ]
        keys = [p["key"] for p in parts]
        for key in keys:
            if key in params or key in {"raw", "include", "cached"}:
                raise SystemExit(f"{path}: part {key} has the name of a parameter")
        raw_keys = [p["key"] for p in parts if p.get("raw")]
        cached_keys = [p["key"] for p in parts if p.get("cached")]

        def part_arg(part: dict) -> str:
            if part.get("paged"):
                return f"{part['key']}: Union[bool, int, None] = None"
            if part.get("settings"):
                literal = ", ".join(json.dumps(s) for s in part["settings"])
                return f"{part['key']}: Union[bool, Literal[{literal}], None] = None"
            return f"{part['key']}: Optional[bool] = None"

        def option_arg(p: dict) -> str:
            n = py_name(p["name"])
            schema = p.get("schema", {})
            if p["name"] == "cached":
                enum = ", ".join(json.dumps(v) for v in schema.get("enum", ["live", "auto", "cache_only"]))
                lit = f"Literal[{enum}]"
                keys_lit = f"Literal[{', '.join(json.dumps(k) for k in cached_keys)}]" if cached_keys else "str"
                return f"{n}: Union[{lit}, Mapping[{keys_lit}, {lit}], None] = None"
            if p["name"].endswith(("_since", "_until")):
                return f"{n}: Union[str, date, datetime, None] = None"
            if schema.get("x-enum"):
                lit = f"Literal[{', '.join(json.dumps(v) for v in schema['x-enum'])}]"
                return f"{n}: Union[{lit}, Sequence[{lit}], None] = None"
            return f"{n}: Optional[{self.models.expr(schema, hint + pascal(p['name']))[0]}] = None"

        options = [p for n, p in params.items() if n not in ids and n != "include"]
        secret = takes_callback_authorization(path, op)

        def signature(lists_only: bool) -> tuple[list[str], list[str], list[str]]:
            chosen = [p for p in parts if p.get("paged")] if lists_only else parts
            chosen_keys = {p["key"] for p in chosen}
            opts = [
                p
                for p in options
                if not (lists_only and p["name"] in ("cursor", "callback_url"))
                and not (
                    lists_only
                    and p["name"].endswith(("_since", "_until"))
                    and p["name"].rsplit("_", 1)[0] not in chosen_keys
                )
            ]
            args = ["self", f"{py_name(ids[0])}: Optional[str] = None"]
            if lists_only:
                args.append("include: Optional[str] = None")
            args.append("*")
            args += [f"{py_name(i)}: Optional[str] = None" for i in ids[1:]]
            args += [part_arg(p) for p in chosen]
            chosen_raw = [k for k in raw_keys if k in chosen_keys]
            if chosen_raw:
                args.append(
                    f"raw: Union[bool, Sequence[Literal[{', '.join(json.dumps(k) for k in chosen_raw)}]], None] = None"
                )
            args += [option_arg(p) for p in opts]
            if secret and not lists_only:
                args.append(f"{CALLBACK_AUTHORIZATION}: Optional[str] = None")
            if not lists_only:
                args.append("include: Optional[str] = None")
            id_map = "{" + ", ".join(f'"{i}": {py_name(i)}' for i in ids) + "}"
            part_map = "{" + ", ".join(f'"{p["key"]}": {p["key"]}' for p in chosen) + "}"
            opt_names = ["include"] + (["raw"] if chosen_raw else []) + [p["name"] for p in opts]
            opt_map = "{" + ", ".join(f'"{n}": {py_name(n)}' for n in opt_names) + "}"
            maps = [id_map, part_map, opt_map]
            if secret and not lists_only:
                maps.append(f'{{"{CALLBACK_AUTHORIZATION_HEADER}": {CALLBACK_AUTHORIZATION}}}')
            return args, maps, [p["key"] for p in chosen]

        id_docs = [
            f"    {py_name(i)}: {' '.join(params[i].get('description', '').split())}" for i in ids if i in params
        ]
        docs = part_docs(op)

        def part_doc(part: dict) -> str:
            key = part["key"]
            how = (
                "True reads its default count, a number reads that many."
                if part.get("paged")
                else (
                    "True reads it; " + " or ".join(f'"{s}"' for s in part["settings"]) + " sets how."
                    if part.get("settings")
                    else "True reads it."
                )
            )
            return f"    {key}: {' '.join(docs.get(key, '').split())} {how}".rstrip()

        def option_doc(p: dict) -> str:
            return f"    {py_name(p['name'])}: {' '.join(p.get('description', '').split())}"

        args, maps, _ = signature(False)
        lead = (
            "Name the parts you want as arguments, such as `posts=20`; with none named, the call reads the default"
            f" parts ({', '.join(defaults)}). `include=` takes the same parts as the API's comma list instead."
        )
        text = [op.get("summary", ""), "", op.get("description", ""), "", lead, "", "Args:"] + id_docs
        text += [part_doc(p) for p in parts]
        if raw_keys:
            text.append("    raw: True, or a list of parts, to read those parts as the platform sent them.")
        text += [option_doc(p) for p in options]
        if secret:
            text.append(f"    {CALLBACK_AUTHORIZATION}: {CALLBACK_AUTHORIZATION_DOC}")
        text.append('    include: The API\'s comma list of parts, such as "account,posts:20". Not with part arguments.')
        lines = overloads(name, args, answer, variants)
        lines += [f"    def {name}({', '.join(args)}) -> {variants[1] if variants else answer}:"]
        lines += docstring("\n".join(text), "        ")
        lines += [f"        return self._client._subject({spec}, {', '.join(maps)})", ""]
        if items:
            union = list(dict.fromkeys(items.values()))
            ret = union[0] if len(union) == 1 else f"Union[{', '.join(union)}]"
            args, maps, _ = signature(True)
            raw_items = variants and any(a.startswith("raw:") for a in args)
            rets = (f"Iterator[{ret}]", "Iterator[Dict[str, Any]]", f"Iterator[Union[{ret}, Dict[str, Any]]]")
            lines += overloads(f"{name}_items", args, rets[0], rets[1:] if raw_items else None)
            lines += [f"    def {name}_items({', '.join(args)}) -> {rets[2] if raw_items else rets[0]}:"]
            first = next(p["key"] for p in parts if p.get("paged"))
            lines += docstring(
                f"Yield each item of one list part of `{name}`, such as `{name}_items(..., {first}=200)` or the API's"
                f' string `"{first}:200"`, across as many calls as it needs, until the list ends. Stop the loop when'
                " you have enough. A count past what one call answers runs as a crawl job, which raises; read it with"
                " `jobs.results`.",
                "        ",
            )
            lines += [f"        return self._client._subject_items({spec}, {', '.join(maps)})", ""]
        return lines

    def plain(self, path: str, method: str, op: dict, name: str, hint: str) -> list[str]:
        params = op.get("parameters", [])
        ok = [(code, json_schema(r, self.doc)) for code, r in op["responses"].items() if code.startswith("2")]
        returns = [
            self.models.expr(s, hint + ("Response" if i == 0 else "Accepted")) for i, (_, s) in enumerate(ok) if s
        ]
        cls = returns[0][2] if returns and returns[0][1] == MODEL else None
        required = [p for p in params if p.get("required")]
        optional = [p for p in params if not p.get("required")]
        args = ["self"] + [f"{py_name(p['name'])}: {self.models.expr(p.get('schema', {}), hint)[0]}" for p in required]
        if optional:
            args.append("*")
            args += [
                f"{py_name(p['name'])}: Optional[{self.models.expr(p.get('schema', {}), hint)[0]}] = None"
                for p in optional
            ]
        path_expr = path
        query = []
        for p in params:
            if p["in"] == "path":
                path_expr = path_expr.replace("{" + p["name"] + "}", "{quote(" + py_name(p["name"]) + ", safe='')}")
            else:
                query.append(f'"{p["name"]}": {py_name(p["name"])}')
        path_lit = ("f" if path_expr != path else "") + f'"{path_expr}"'
        doc_lines = [op.get("summary", ""), "", op.get("description", "")]
        documented = [p for p in params if p.get("description")]
        if documented:
            doc_lines += ["", "Args:"] + [
                f"    {py_name(p['name'])}: {' '.join(p['description'].split())}" for p in documented
            ]
        ret = cls or "Any"
        lines = [f"    def {name}({', '.join(args)}) -> {ret}:"]
        lines += docstring("\n".join(doc_lines), "        ")
        q = "{" + ", ".join(query) + "}"
        if cls:
            lines += [f'        return self._client._model({cls}, "{method.upper()}", {path_lit}, {q})', ""]
        else:
            lines += [f'        return self._client._call("{method.upper()}", {path_lit}, {q})', ""]
        return lines

    def module(self) -> str:
        model_blocks = self.models.render()
        tables = [
            f"{name}._fields = {{**{base}._fields, **{fields_table(fields)}}}"
            if (base := self.models.bases.get(name))
            else f"{name}._fields = {fields_table(fields)}"
            for name, fields in self.models.classes.items()
        ]
        tables += [f"{name}._renamed = {json.dumps(r)}" for name, r in self.models.renamed.items()]
        names = list(self.models.classes) + self.answer_names
        out = [
            "# Generated by scripts/generate.py from openapi.json. Do not edit.",
            "from __future__ import annotations",
            "",
            "from datetime import date, datetime",
            "from typing import (",
            "    TYPE_CHECKING, Any, Dict, Iterator, List, Literal, Mapping, Optional, Sequence, Union, overload",
            ")",
            "from urllib.parse import quote",
            "",
            "from ._models import MODEL, MODELS, PLAIN, Answer, Model, Page",
            "from ._query import Part, Subject",
            "",
            "if TYPE_CHECKING:",
            "    from ._client import Virev",
            "",
            "",
        ]
        out += ["__all__ = ["] + [f'    "{n}",' for n in sorted(names)] + ["]", "", ""]
        out += model_blocks + self.answers
        out += tables + self.tables + ["", ""] + self.specs + [""]
        for namespace, lines in self.namespaces.items():
            out += [
                f"class {self.titles[namespace]}:",
                "    def __init__(self, client: Virev) -> None:",
                "        self._client = client",
                "",
            ]
            out += lines
            out += [""]
        out += ["class Resources:", "    def __init__(self) -> None:"]
        out += [f"        self.{ns} = {self.titles[ns]}(self)  # type: ignore[arg-type]" for ns in self.namespaces]
        out += ["", "", "_ = (PLAIN, MODEL, MODELS, Any, Dict, List)"]
        return "\n".join(out).rstrip() + "\n"


def render(doc: dict) -> str:
    return Render(doc).run()


def generate(doc: dict) -> str:
    """_generated.py as rendered from `doc`, formatted by the package's ruff."""
    return subprocess.run(
        ["uv", "run", "--frozen", "--project", str(ROOT), "ruff", "format", "--stdin-filename", str(OUTPUT), "-"],
        input=render(doc),
        capture_output=True,
        text=True,
        check=True,
        cwd=ROOT,
    ).stdout


def main(argv: list[str]) -> int:
    if any(a != "--from-snapshot" for a in argv):
        raise SystemExit("usage: python scripts/generate.py [--from-snapshot]")
    if "--from-snapshot" not in argv:
        url = os.environ.get("VIREV_OPENAPI_URL", DEFAULT_URL)
        with urllib.request.urlopen(url) as response:
            doc = trim(json.load(response))
        # The JS generator writes the same JSON with JSON.stringify(doc, null, "\t") and formats it with Prettier, as
        # the main repo's commit does to this file.
        SNAPSHOT.write_text(json.dumps(doc, indent="\t", ensure_ascii=False) + "\n")
    OUTPUT.write_text(generate(json.loads(SNAPSHOT.read_text())))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
