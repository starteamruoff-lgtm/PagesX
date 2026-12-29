"""Middle-layer access to Pages text comments and their replies."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import struct
from typing import TYPE_CHECKING

from .protobuf import Message
from .stylesheet import RGBColor, decode_color
from .text import LocatedObject, parse_reference

if TYPE_CHECKING:
    from .pages import PagesDocument


TYPE_ANNOTATION_AUTHOR = 212
TYPE_HIGHLIGHT = 2013
TYPE_COMMENT_STORAGE = 3056

STORAGE_TABLE_OVERLAPPING_HIGHLIGHT = 25
HIGHLIGHT_COMMENT_STORAGE = 1
COMMENT_TEXT = 1
COMMENT_CREATION_DATE = 2
COMMENT_AUTHOR = 3
COMMENT_REPLIES = 4
AUTHOR_NAME = 1

_APPLE_EPOCH = datetime(2001, 1, 1, tzinfo=timezone.utc)


def _reference(message: Message, number: int) -> int | None:
    field = message.one(number)
    return None if field is None else parse_reference(bytes(field.value))


def _date(message: Message) -> datetime | None:
    field = message.one(COMMENT_CREATION_DATE)
    if field is None:
        return None
    value = Message.parse(bytes(field.value)).one(1)
    if value is None or value.wire_type != 1:
        return None
    seconds = struct.unpack("<d", int(value.value).to_bytes(8, "little"))[0]
    return _APPLE_EPOCH + timedelta(seconds=seconds)


@dataclass
class CommentStore:
    """One type-3056 comment storage, optionally attached to a text range."""

    document: "PagesDocument"
    object: LocatedObject
    highlight: LocatedObject | None = None
    start_utf16: int | None = None
    end_utf16: int | None = None

    @property
    def text(self) -> str:
        field = self.object.message.one(COMMENT_TEXT)
        return "" if field is None else bytes(field.value).decode("utf-8", "replace")

    @text.setter
    def text(self, value: str) -> None:
        if not isinstance(value, str):
            raise TypeError("comment text must be a string")
        field = self.object.message.one(COMMENT_TEXT)
        if field is None:
            self.object.message.add_bytes(COMMENT_TEXT, value.encode("utf-8"))
        else:
            field.set_bytes(value.encode("utf-8"))

    @property
    def author_object(self) -> LocatedObject | None:
        identifier = _reference(self.object.message, COMMENT_AUTHOR)
        author = self.document.objects().get(identifier) if identifier is not None else None
        if author is None or author.info.type_id != TYPE_ANNOTATION_AUTHOR:
            return None
        return author

    @property
    def author(self) -> str:
        author = self.author_object
        if author is None:
            return ""
        field = author.message.one(AUTHOR_NAME)
        return "" if field is None else bytes(field.value).decode("utf-8", "replace")

    @property
    def annotation_color(self) -> RGBColor | None:
        author = self.author_object
        if author is None:
            return None
        field = author.message.one(2)
        return None if field is None else decode_color(bytes(field.value))

    @property
    def timestamp(self) -> datetime | None:
        return _date(self.object.message)

    @property
    def identifier(self) -> int:
        return self.object.segment.identifier

    @property
    def comment_id(self) -> int:
        return (
            self.highlight.segment.identifier
            if self.highlight is not None
            else self.object.segment.identifier
        )

    @property
    def replies(self) -> list["CommentStore"]:
        objects = self.document.objects()
        result: list[CommentStore] = []
        for field in self.object.message.get(COMMENT_REPLIES):
            identifier = parse_reference(bytes(field.value))
            reply = objects.get(identifier) if identifier is not None else None
            if reply is not None and reply.info.type_id == TYPE_COMMENT_STORAGE:
                result.append(CommentStore(self.document, reply))
        return result


def storage_comments(
    document: "PagesDocument", storage: LocatedObject
) -> list[CommentStore]:
    """Return comments anchored by storage field 25 in document order."""
    table_field = storage.message.one(STORAGE_TABLE_OVERLAPPING_HIGHLIGHT)
    if table_field is None:
        return []
    objects = document.objects()
    result: list[CommentStore] = []
    table = Message.parse(bytes(table_field.value))
    for raw in table.get(1):
        entry = Message.parse(bytes(raw.value))
        range_field = entry.one(1)
        highlight_ref = entry.one(2)
        if range_field is None or highlight_ref is None:
            continue
        range_message = Message.parse(bytes(range_field.value))
        location = range_message.one(1)
        length = range_message.one(2)
        highlight_id = parse_reference(bytes(highlight_ref.value))
        highlight = objects.get(highlight_id) if highlight_id is not None else None
        if (
            location is None
            or length is None
            or highlight is None
            or highlight.info.type_id != TYPE_HIGHLIGHT
        ):
            continue
        comment_id = _reference(highlight.message, HIGHLIGHT_COMMENT_STORAGE)
        comment = objects.get(comment_id) if comment_id is not None else None
        if comment is None or comment.info.type_id != TYPE_COMMENT_STORAGE:
            continue
        start = int(location.value)
        result.append(
            CommentStore(
                document,
                comment,
                highlight=highlight,
                start_utf16=start,
                end_utf16=start + int(length.value),
            )
        )
    return sorted(result, key=lambda item: (item.start_utf16 or 0, item.comment_id))
