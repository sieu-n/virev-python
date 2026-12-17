"""How a subject method's named arguments become the API's query: the parts as one `include` comma list, each entry
written `<part>[:<setting>][:raw][@<cached>]`, and the other arguments as they are."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timezone
from typing import Any, Dict, Generic, Mapping, Optional, Sequence, Tuple, Type, TypeVar, Union

from ._models import Answer

A = TypeVar("A", bound=Answer)

CACHED = ("live", "auto", "cache_only")


@dataclass(frozen=True)
class Part:
    """One part a subject can include, as the OpenAPI document's `x-parts` lists it."""

    key: str
    paged: bool = False
    raw: bool = False
    cached: bool = False
    settings: Tuple[str, ...] = ()
    since: Optional[str] = None
    until: Optional[str] = None


@dataclass(frozen=True)
class Subject(Generic[A]):
    """One `/v2/<platform>/<subject>` endpoint: its path, answer class, subject fields and parts."""

    path: str
    answer: Type[A]
    fields: Tuple[str, ...]
    parts: Tuple[Part, ...]
    defaults: Tuple[str, ...] = ()
    # The answer classes of a subject with a part that has a raw form: every such part read raw, and some of them.
    raw_answer: Optional[Type[Answer]] = None
    mixed_answer: Optional[Type[Answer]] = None

    def part(self, key: str) -> Part:
        for part in self.parts:
            if part.key == key:
                return part
        raise KeyError(key)

    def answer_class(self, include: str) -> Type[Answer]:
        """The class of the answer to an `include` list: the plain answer with no part read raw, the raw answer when
        every listed part that has a raw form is read raw, else the mixed one."""
        entries = [e.split("@")[0].split(":") for e in include.split(",") if e]
        raw = [e[0] for e in entries if "raw" in e[1:]]
        if not raw or self.raw_answer is None or self.mixed_answer is None:
            return self.answer
        rawable = [e[0] for e in entries if e[0] in [p.key for p in self.parts] and self.part(e[0]).raw]
        return self.raw_answer if set(rawable) <= set(raw) else self.mixed_answer


def build_query(
    subject: Subject[Any],
    ids: Mapping[str, Optional[str]],
    parts: Mapping[str, Any],
    options: Mapping[str, Any],
) -> Dict[str, str]:
    """The query string of one call. Raises TypeError or ValueError, before any request, on arguments the API would
    refuse with a 400 that this SDK can see."""
    given = {k: v for k, v in ids.items() if v is not None}
    if not given:
        raise TypeError(f"pass {' or '.join(subject.fields)}")
    if len(given) > 1:
        raise TypeError(f"pass one of {', '.join(subject.fields)}, not {' and '.join(given)}")
    query: Dict[str, str] = {k: str(v) for k, v in given.items()}

    include = options.get("include")
    raw = options.get("raw")
    cached = options.get("cached")
    per_part_cached = cached if isinstance(cached, Mapping) else None
    named = {k: v for k, v in parts.items() if v is not None and v is not False}
    if include is not None:
        if any(v is not None for v in parts.values()) or raw or per_part_cached:
            raise TypeError(
                "pass the parts as arguments, such as posts=20, or as include=, not both;"
                " raw= and a per-part cached= also go into include, so write them there"
            )
        query["include"] = str(include)
    elif named or raw or per_part_cached:
        query["include"] = include_entries(subject, named, raw, per_part_cached)
    elif any(v is not None for v in parts.values()):
        raise ValueError("every part argument is False, so the call would read nothing; set one to True")

    if isinstance(cached, str):
        if cached not in CACHED:
            raise ValueError(f"cached takes {', '.join(CACHED)}, not {cached!r}")
        query["cached"] = cached
    elif cached is not None and per_part_cached is None:
        raise TypeError("cached takes a string such as 'live', or a dict of part to string such as {'posts': 'live'}")

    for name, value in options.items():
        if name in ("include", "raw", "cached") or value is None:
            continue
        query[name] = _wire_option(name, value)
    return query


def include_entries(
    subject: Subject[Any],
    named: Mapping[str, Any],
    raw: Union[bool, Sequence[str], None],
    cached: Optional[Mapping[str, str]],
) -> str:
    """The `include` comma list of the parts named as arguments, in raw= or in a per-part cached=, in the subject's own
    part order, or of its default parts when only raw=True is given."""
    if isinstance(raw, str):
        raise TypeError("raw takes True or a list of parts, such as raw=['posts']")
    listed = set(named) | (set(raw) if raw and raw is not True else set()) | set(cached or {})
    keys = list(listed) if listed else list(subject.defaults)
    if raw is True:
        raw_keys = {k for k in keys if k in [p.key for p in subject.parts] and subject.part(k).raw}
    else:
        raw_keys = set(raw or ())
    order = [p.key for p in subject.parts]
    unknown = [k for k in keys if k not in order]
    if unknown:
        raise ValueError(f"{subject.path} has no part {unknown[0]!r}; its parts are {', '.join(order)}")
    entries = []
    for key in sorted(keys, key=order.index):
        part = subject.part(key)
        entry = key + _setting(part, named.get(key, True))
        if key in raw_keys:
            if not part.raw:
                raise ValueError(f"{key} has no raw form, so leave it out of raw")
            entry += ":raw"
        age = (cached or {}).get(key)
        if age is not None:
            if age not in CACHED:
                raise ValueError(f"cached[{key!r}] takes {', '.join(CACHED)}, not {age!r}")
            if not part.cached:
                raise ValueError(f"{key} keeps its own saved answer, so it takes no cached setting")
            entry += "@" + age
        entries.append(entry)
    return ",".join(entries)


def _setting(part: Part, value: Any) -> str:
    if value is True:
        return ""
    if part.paged:
        if isinstance(value, int) and not isinstance(value, bool):
            if value < 1:
                raise ValueError(f"{part.key} takes a count of 1 or more, or True for its default count")
            return f":{value}"
        raise TypeError(f"{part.key} takes True or a count such as {part.key}=50, not {value!r}")
    if part.settings:
        if value in part.settings:
            return f":{value}"
        words = " or ".join(repr(s) for s in part.settings)
        raise ValueError(f"{part.key} takes True or {words}, not {value!r}")
    raise TypeError(f"{part.key} takes True, not {value!r}")


def _wire_option(name: str, value: Any) -> str:
    if isinstance(value, datetime):
        moment = value if value.tzinfo else value.replace(tzinfo=timezone.utc)
        return moment.isoformat()
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (list, tuple, set, frozenset)):
        return ",".join(str(v) for v in value)
    return str(value)
