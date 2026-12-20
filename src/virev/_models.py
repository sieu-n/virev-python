"""The answer objects every call returns: a Model per JSON object, a Page per list part, an Answer per subject call.

Attributes are the typed view, generated from the OpenAPI document (_generated.py). Indexing reads the JSON as the API
sent it, so `answer.account.followers_count` and `answer["data"]["account"]["followers"]` are the same number.
"""

from __future__ import annotations

from typing import (
    TYPE_CHECKING,
    Any,
    Callable,
    ClassVar,
    Dict,
    Iterable,
    Iterator,
    List,
    Mapping,
    Optional,
    Tuple,
    TypeVar,
)

if TYPE_CHECKING:
    import pandas  # pyright: ignore[reportMissingImports]

# How a field's JSON value becomes its attribute: as it is, as one Model, or as a list of Models.
PLAIN, MODEL, MODELS = 0, 1, 2
Field = Tuple[str, int, Optional[type]]

REPR_FIELDS = 8
NESTED_REPR_FIELDS = 3
REPR_TEXT = 48


class Model(Mapping[str, Any]):
    """One JSON object of an answer. Read its fields as attributes, or read the JSON keys with `model["key"]`.

    A field the API added after this SDK was generated has no typed attribute yet, and `model.<key>` still reads it.
    `to_dict()` returns the JSON object as the API sent it.
    """

    # attribute -> (JSON key, how it converts, the Model class of a nested object)
    _fields: ClassVar[Dict[str, Field]] = {}
    # JSON key -> attribute, for a count renamed because a list part of the same subject has its name
    _renamed: ClassVar[Dict[str, str]] = {}

    def __init__(self, raw: Mapping[str, Any]) -> None:
        if not isinstance(raw, Mapping):
            raise TypeError(f"{type(self).__name__} takes a JSON object, not {type(raw).__name__}")
        self.__dict__["_raw"] = raw
        for attr, (key, kind, cls) in self._fields.items():
            self.__dict__[attr] = _convert(raw.get(key), kind, cls)

    def __getattr__(self, name: str) -> Any:
        if name.startswith("_"):
            raise AttributeError(name)
        renamed = type(self)._renamed.get(name)
        if renamed:
            raise AttributeError(
                f"{type(self).__name__}.{name} is the count, named {renamed}; the list itself is the answer's"
                f" {name} part, such as answer.{name}"
            )
        raw = self.__dict__.get("_raw", {})
        if name in raw:
            return raw[name]
        raise AttributeError(f"{type(self).__name__} has no field {name!r}")

    def __dir__(self) -> List[str]:
        own = set(super().__dir__())
        return sorted(own | {k for k in self.__dict__.get("_raw", {}) if k.isidentifier()} - set(self._renamed))

    def __getitem__(self, key: str) -> Any:
        return self._raw[key]

    def __iter__(self) -> Iterator[str]:
        return iter(self._raw)

    def __len__(self) -> int:
        return len(self._raw)

    def to_dict(self) -> Dict[str, Any]:
        """The JSON object as the API sent it."""
        return dict(self._raw)

    def to_pandas(self) -> pandas.DataFrame:
        """A one-row pandas DataFrame of this object, nested fields flattened into `parent.child` columns."""
        return to_pandas([self])

    def __repr__(self) -> str:
        return _repr_model(self, REPR_FIELDS)


A = TypeVar("A", bound="Answer")
T = TypeVar("T")


class Page(List[T]):
    """One list part of an answer: a list of its items, plus `has_more` and `next_cursor`.

    `next_page()` reads the next items with the same call, and `auto_paging_iter()` yields every item from this page on,
    calling again until the list ends. Stop the loop when you have enough, because each call bills its items.

    A list part read with `raw` is a Page of the network's own pages, each a dict as the network sent it.
    """

    def __init__(
        self,
        raw: Mapping[str, Any],
        item: Optional[Callable[[Mapping[str, Any]], T]],
        fetch: Optional[Callable[[str], Optional[Page[T]]]] = None,
        key: str = "items",
    ) -> None:
        super().__init__(item(x) if item is not None and isinstance(x, Mapping) else x for x in raw.get(key) or [])
        self._raw = raw
        self._fetch = fetch
        self.next_cursor: Optional[str] = raw.get("next_cursor")
        self.has_more: bool = bool(raw.get("has_more"))
        self.resumes_at: Optional[str] = raw.get("resumes_at")
        # The network's own count of the whole list as its first page states it, such as a TikTok video's comment total;
        # None where the network states none.
        self.total: Optional[int] = raw.get("total")

    def next_page(self) -> Optional[Page[T]]:
        """The next items of this list, read with the same call and this page's `next_cursor`, or None at the end."""
        if not self.has_more or not self.next_cursor:
            return None
        if self._fetch is None:
            raise ValueError("this page did not come from a call, so it cannot read on")
        return self._fetch(self.next_cursor)

    def auto_paging_iter(self) -> Iterator[T]:
        """Every item from this page on, across as many calls as the list needs."""
        page: Optional[Page[T]] = self
        while page is not None:
            yield from page
            page = page.next_page()

    def to_dict(self) -> Dict[str, Any]:
        """The list as the API sent it: `items` (`pages` when read raw), `next_cursor` and `has_more`."""
        return dict(self._raw)

    def to_pandas(self) -> pandas.DataFrame:
        """A pandas DataFrame with one row per item, nested fields flattened into `parent.child` columns."""
        return to_pandas(self)

    def __repr__(self) -> str:
        kind = type(self[0]).__name__ if self and isinstance(self[0], Model) else "item"
        more = f", has_more=True, next_cursor={_short(self.next_cursor)}" if self.has_more else ""
        return f"Page({len(self)} {kind}{'' if len(self) == 1 or kind == 'item' else 's'}{more})"


class Answer(Model):
    """The answer of one subject call: each part you asked for as an attribute, plus the call's meta.

    A part that failed is None, named in `errors`, and not billed. A list past what one call answers is None too, and
    `crawl_jobs` names the crawl job that reads it.
    """

    # part key -> the Model class of the part, and whether it is a list part read through a Page
    _parts: ClassVar[Dict[str, Tuple[str, int, Optional[type], bool]]] = {}

    def __init__(
        self, raw: Mapping[str, Any], fetch: Optional[Callable[[str, str], Optional[Page[Any]]]] = None
    ) -> None:
        super().__init__(raw)
        data = raw.get("data") or {}
        meta = raw.get("meta") or {}
        read_raw = {p.get("part") for p in meta.get("parts") or [] if isinstance(p, Mapping) and p.get("raw")}
        for attr, (key, kind, cls, paged) in self._parts.items():
            value = data.get(key)
            read_on = (lambda cursor, part=key: fetch(part, cursor)) if fetch else None
            if key in read_raw and paged and isinstance(value, Mapping) and isinstance(value.get("pages"), list):
                # A list read raw answers the network's own pages, which its Page holds as items.
                self.__dict__[attr] = Page(value, None, read_on, key="pages")
            elif value is None or key in read_raw:
                self.__dict__[attr] = value
            elif paged and isinstance(value, Mapping) and cls is not None:
                self.__dict__[attr] = Page(value, cls, read_on)
            else:
                self.__dict__[attr] = _convert(value, kind, cls)

    @property
    def cost(self) -> Optional[str]:
        """What the call cost, such as "$0.003834"."""
        return self._raw.get("meta", {}).get("cost")

    @property
    def balance(self) -> Optional[str]:
        """The workspace's balance after the call."""
        return self._raw.get("meta", {}).get("balance")

    @property
    def request_id(self) -> Optional[str]:
        """The call's request id, which support asks for."""
        return self._raw.get("meta", {}).get("request_id")

    def __repr__(self) -> str:
        lines = []
        for attr in self._parts:
            value = self.__dict__.get(attr)
            if value is not None:
                lines.append(f"{attr}={_short(value, REPR_FIELDS)}")
        if self.__dict__.get("errors"):
            lines.append(f"errors={[(e.part, e.code) for e in self.errors]}")
        if self.__dict__.get("crawl_jobs"):
            lines.append(f"crawl_jobs={[(j['part'], j['id']) for j in self._raw.get('jobs') or []]}")
        lines += [f"cost={self.cost!r}", f"request_id={self.request_id!r}"]
        return f"{type(self).__name__}(\n" + "".join(f"    {line},\n" for line in lines) + ")"


def to_pandas(items: Iterable[Any]) -> pandas.DataFrame:
    """A pandas DataFrame with one row per item of `items`, such as a Page or what an `_items` method yields.

    Nested objects become `parent.child` columns. pandas is not a dependency of virev, so install it first.
    """
    try:
        import pandas  # pyright: ignore[reportMissingImports]
    except ImportError as e:
        raise ImportError("to_pandas needs pandas: pip install pandas") from e
    rows = [item.to_dict() if isinstance(item, Model) else item for item in items]
    return pandas.json_normalize(rows)


def _convert(value: Any, kind: int, cls: Optional[type]) -> Any:
    if value is None or cls is None or kind == PLAIN:
        return value
    if kind == MODEL:
        return cls(value) if isinstance(value, Mapping) else value
    if isinstance(value, list):
        return [cls(v) if isinstance(v, Mapping) else v for v in value]
    return value


def _short(value: Any, fields: int = NESTED_REPR_FIELDS) -> str:
    if isinstance(value, Model):
        return _repr_model(value, fields)
    if isinstance(value, Page):
        return repr(value)
    if isinstance(value, str) and len(value) > REPR_TEXT:
        return repr(value[: REPR_TEXT - 1] + "\u2026")
    if isinstance(value, list):
        if value and isinstance(value[0], Model):
            return f"[{len(value)} {type(value[0]).__name__}]"
        text = repr(value)
        return text if len(text) <= REPR_TEXT else f"[{len(value)} items]"
    if isinstance(value, dict):
        text = repr(value)
        return text if len(text) <= REPR_TEXT else f"{{{len(value)} keys}}"
    return repr(value)


def _repr_model(model: Model, fields: int) -> str:
    shown = []
    for attr in type(model)._fields:
        value = model.__dict__.get(attr)
        if value is None or value == [] or value == {} or value == "":
            continue
        if len(shown) == fields:
            shown.append("\u2026")
            break
        shown.append(f"{attr}={_short(value)}")
    return f"{type(model).__name__}({', '.join(shown)})"
