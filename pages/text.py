"""Schema-aware helpers for TSWP storage and character styles."""

from __future__ import annotations

from dataclasses import dataclass

from .iwa import ArchiveSegment, MessageInfo
from .protobuf import Message, encode_varint, read_varint

TYPE_STORAGE = 2001
TYPE_CHARACTER_STYLE = 2021
TYPE_PARAGRAPH_STYLE = 2022

STORAGE_TEXT = 3
STORAGE_TABLE_PARA_STYLE = 5
STORAGE_TABLE_CHAR_STYLE = 8
STORAGE_TABLE_SECTION = 17
STYLE_SUPER = 1
STYLE_CHAR_PROPERTIES = 11
CHAR_BOLD = 1
CHAR_FONT_NAME = 5
DEFAULT_BOLD_FONT_NAME = "PUDReiminPr6N-Bold"

INDEXED_STORAGE_TABLES = (
    5, 6, 7, 8, 9, 11, 12, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 27, 28
)
OVERLAPPING_STORAGE_TABLES = (25, 26)


@dataclass(frozen=True)
class AttributeRun:
    character_index: int
    object_id: int | None


@dataclass
class LocatedObject:
    filename: str
    segment: ArchiveSegment
    info: MessageInfo
    message: Message


def parse_reference(data: bytes) -> int | None:
    message = Message.parse(data)
    field = message.one(1)
    return int(field.value) if field is not None else None


def make_reference(identifier: int) -> bytes:
    message = Message()
    message.add_varint(1, identifier)
    return message.encode()


def parse_attribute_table(data: bytes) -> list[AttributeRun]:
    table = Message.parse(data)
    result: list[AttributeRun] = []
    for raw_entry in table.get(1):
        entry = Message.parse(bytes(raw_entry.value))
        index = entry.one(1)
        if index is None:
            raise ValueError("ObjectAttributeTable entry lacks character_index")
        obj = entry.one(2)
        result.append(AttributeRun(int(index.value), parse_reference(bytes(obj.value)) if obj else None))
    return sorted(result, key=lambda item: item.character_index)


def encode_attribute_table(runs: list[AttributeRun]) -> bytes:
    table = Message()
    for run in sorted(runs, key=lambda item: item.character_index):
        entry = Message()
        entry.add_varint(1, run.character_index)
        if run.object_id is not None:
            entry.add_bytes(2, make_reference(run.object_id))
        table.add_bytes(1, entry.encode())
    return table.encode()


def style_at(runs: list[AttributeRun], index: int) -> int | None:
    current = None
    for run in runs:
        if run.character_index > index:
            break
        current = run.object_id
    return current


def replace_style_range(
    runs: list[AttributeRun],
    start: int,
    end: int,
    style_id: int | None,
    *,
    compact: bool = True,
) -> list[AttributeRun]:
    if start < 0 or end <= start:
        raise ValueError("range must be non-empty and non-negative")
    restore = style_at(runs, end)
    result = [run for run in runs if not (start <= run.character_index < end)]
    result = [run for run in result if run.character_index not in (start, end)]
    result.extend([AttributeRun(start, style_id), AttributeRun(end, restore)])
    result.sort(key=lambda item: item.character_index)
    if not compact:
        # Paragraph tables use explicit entries as paragraph boundaries, including
        # adjacent entries with the same effective style. They must survive a
        # style edit even though they are redundant for style lookup alone.
        return result
    # Adjacent entries with the same effective style are redundant.
    compact: list[AttributeRun] = []
    for run in result:
        if compact and compact[-1].object_id == run.object_id:
            continue
        compact.append(run)
    return compact


def utf16_length(text: str) -> int:
    return len(text.encode("utf-16-le")) // 2


def rewrite_indexed_table(
    data: bytes, start: int, end: int, replacement_length: int
) -> bytes:
    """Rewrite a character-indexed attribute table after one text replacement."""
    delta = replacement_length - (end - start)
    table = Message.parse(data)
    rewritten = []
    for raw in table.fields:
        if raw.number != 1 or raw.wire_type != 2:
            rewritten.append(raw)
            continue
        entry = Message.parse(bytes(raw.value))
        index = entry.one(1)
        if index is None or index.wire_type != 0:
            raise ValueError("attribute-table entry lacks a varint character_index")
        value = int(index.value)
        if start < value < end:
            continue
        if value >= end:
            index.set_varint(value + delta)
            raw.set_bytes(entry.encode())
        rewritten.append(raw)
    # A deletion can move the restore boundary at ``end`` onto an existing
    # boundary at ``start``. Pages rejects a paragraph-style table containing
    # duplicate offsets, so retain the later entry (the style after the
    # deleted range) for every indexed attribute table.
    seen_indices: set[int] = set()
    deduplicated_reversed = []
    for raw in reversed(rewritten):
        if raw.number != 1 or raw.wire_type != 2:
            deduplicated_reversed.append(raw)
            continue
        entry = Message.parse(bytes(raw.value))
        index = entry.one(1)
        if index is None or index.wire_type != 0:
            deduplicated_reversed.append(raw)
            continue
        value = int(index.value)
        if value in seen_indices:
            continue
        seen_indices.add(value)
        deduplicated_reversed.append(raw)
    table.fields = list(reversed(deduplicated_reversed))
    return table.encode()


def rewrite_overlapping_table(
    data: bytes, start: int, end: int, replacement_length: int
) -> bytes:
    """Rewrite TSP.Range entries in an OverlappingFieldAttributeTable."""
    delta = replacement_length - (end - start)

    def left_position(value: int) -> int:
        if value <= start:
            return value
        if value >= end:
            return value + delta
        return start

    def right_position(value: int) -> int:
        if value <= start:
            return value
        if value >= end:
            return value + delta
        return start + replacement_length

    table = Message.parse(data)
    for raw in table.get(1):
        entry = Message.parse(bytes(raw.value))
        range_field = entry.one(1)
        if range_field is None:
            raise ValueError("overlapping attribute entry lacks TSP.Range")
        range_message = Message.parse(bytes(range_field.value))
        location = range_message.one(1)
        length = range_message.one(2)
        if location is None or length is None:
            raise ValueError("TSP.Range lacks location or length")
        old_start = int(location.value)
        old_end = old_start + int(length.value)
        new_start = left_position(old_start)
        new_end = max(new_start, right_position(old_end))
        location.set_varint(new_start)
        length.set_varint(new_end - new_start)
        range_field.set_bytes(range_message.encode())
        raw.set_bytes(entry.encode())
    return table.encode()


def replace_storage_text(
    storage: LocatedObject, start: int, end: int, value: str
) -> int:
    """Replace a UTF-16 range and propagate offsets through all storage tables."""
    if not isinstance(value, str):
        raise TypeError("replacement text must be a string")
    text = "".join(bytes(field.value).decode("utf-8") for field in storage.message.get(3))
    total = utf16_length(text)
    if start < 0 or end < start or end > total:
        raise ValueError("replacement range must be ordered and within storage text")
    if start == end and not value:
        return 0
    start_cp = utf16_to_codepoint(text, start)
    end_cp = utf16_to_codepoint(text, end)
    updated_text = text[:start_cp] + value + text[end_cp:]
    replacement_length = utf16_length(value)

    text_fields = storage.message.get(3)
    if text_fields:
        text_fields[0].set_bytes(updated_text.encode("utf-8"))
        storage.message.fields = [
            field
            for field in storage.message.fields
            if field.number != 3 or field is text_fields[0]
        ]
    else:
        storage.message.add_bytes(3, updated_text.encode("utf-8"))

    for number in INDEXED_STORAGE_TABLES:
        field = storage.message.one(number)
        if field is not None:
            rewritten = rewrite_indexed_table(
                bytes(field.value), start, end, replacement_length
            )
            runs = (
                parse_attribute_table(rewritten)
                if number == STORAGE_TABLE_SECTION
                else []
            )
            if number == STORAGE_TABLE_SECTION and start == end == 0:
                # A section table must always cover the first character.  The
                # generic insertion rule moves a boundary at the insertion
                # point to the right, which would leave newly inserted text in
                # an empty document without a section.
                if runs and runs[0].character_index > 0:
                    runs.insert(0, AttributeRun(0, runs[0].object_id))
            if number == STORAGE_TABLE_SECTION:
                compact: list[AttributeRun] = []
                for run in runs:
                    if compact and compact[-1].object_id == run.object_id:
                        continue
                    compact.append(run)
                rewritten = encode_attribute_table(compact)
            field.set_bytes(rewritten)
    for number in OVERLAPPING_STORAGE_TABLES:
        field = storage.message.one(number)
        if field is not None:
            field.set_bytes(
                rewrite_overlapping_table(bytes(field.value), start, end, replacement_length)
            )
    return replacement_length - (end - start)


def unpack_packed_varints(data: bytes) -> list[int]:
    values: list[int] = []
    pos = 0
    while pos < len(data):
        value, pos = read_varint(data, pos)
        values.append(value)
    return values


def add_object_reference(info: MessageInfo, identifier: int) -> None:
    fields = info.message.get(5)
    if fields:
        field = fields[0]
        values = unpack_packed_varints(bytes(field.value))
        if identifier not in values:
            field.set_bytes(bytes(field.value) + encode_varint(identifier))
            info.field.children = info.message
            info.field.dirty = True
    else:
        info.message.add_bytes(5, encode_varint(identifier))
        info.field.children = info.message
        info.field.dirty = True


def codepoint_to_utf16(text: str, index: int) -> int:
    if index < 0 or index > len(text):
        raise IndexError("text index out of bounds")
    return len(text[:index].encode("utf-16-le")) // 2


def utf16_to_codepoint(text: str, index: int) -> int:
    if index < 0:
        raise IndexError("UTF-16 index out of bounds")
    units = 0
    for position, character in enumerate(text):
        if units == index:
            return position
        units += 2 if ord(character) > 0xFFFF else 1
        if units > index:
            raise ValueError("UTF-16 index splits a surrogate pair")
    if units == index:
        return len(text)
    raise IndexError("UTF-16 index out of bounds")
