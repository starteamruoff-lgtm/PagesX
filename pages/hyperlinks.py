"""Middle-layer access to TSWP smart-field hyperlink runs."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from .text import LocatedObject, parse_attribute_table

if TYPE_CHECKING:
    from .pages import PagesDocument


TYPE_HYPERLINK_FIELD = 2032
STORAGE_TABLE_SMART_FIELDS = 11
HYPERLINK_URL = 2


@dataclass
class HyperlinkStore:
    object: LocatedObject
    start_utf16: int
    end_utf16: int

    @property
    def url(self) -> str:
        field = self.object.message.one(HYPERLINK_URL)
        return "" if field is None else bytes(field.value).decode("utf-8", "replace")

    @url.setter
    def url(self, value: str) -> None:
        if not isinstance(value, str):
            raise TypeError("hyperlink URL must be a string")
        field = self.object.message.one(HYPERLINK_URL)
        if field is None:
            self.object.message.add_bytes(HYPERLINK_URL, value.encode("utf-8"))
        else:
            field.set_bytes(value.encode("utf-8"))


def storage_hyperlinks(
    document: "PagesDocument", storage: LocatedObject
) -> list[HyperlinkStore]:
    field = storage.message.one(STORAGE_TABLE_SMART_FIELDS)
    if field is None:
        return []
    objects = document.objects()
    runs = parse_attribute_table(bytes(field.value))
    result: list[HyperlinkStore] = []
    for index, run in enumerate(runs):
        obj = objects.get(run.object_id) if run.object_id is not None else None
        if obj is None or obj.info.type_id != TYPE_HYPERLINK_FIELD:
            continue
        end = runs[index + 1].character_index if index + 1 < len(runs) else run.character_index
        if end > run.character_index:
            result.append(HyperlinkStore(obj, run.character_index, end))
    return result
