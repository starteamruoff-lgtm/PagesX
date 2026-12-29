"""Schema-light cloning for complete iWork component subgraphs.

The high-level table and image insertion APIs use this module to duplicate a
Pages-authored object graph.  Shared stylesheet objects remain shared while
owned archive objects, standalone component locators, UUID registrations, and
cross-component references receive fresh identities.
"""

from __future__ import annotations

from dataclasses import dataclass
import uuid
from zipfile import ZipInfo

from .iwa import ArchiveSegment, IWAFile, MessageInfo
from .metadata import (
    COMPONENT_EXTERNAL_REFERENCES,
    COMPONENT_IDENTIFIER,
    COMPONENT_LOCATOR,
    COMPONENT_OBJECT_UUID_MAP,
    COMPONENT_PREFERRED_LOCATOR,
    PACKAGE_COMPONENTS,
    component_name,
    object_uuid_map,
    package_revision_identifier,
    register_component_object,
)
from .pages import PagesDocument, StoredEntry
from .protobuf import Message, ProtobufError, encode_varint, read_varint
from .text import (
    AttributeRun,
    LocatedObject,
    add_object_reference,
    encode_attribute_table,
    parse_attribute_table,
    unpack_packed_varints,
)


@dataclass(frozen=True)
class GraphClone:
    """The old-to-new identity map and cloned root object."""

    root: LocatedObject
    identifiers: dict[int, int]
    component_identifiers: dict[int, int]


def _set_varint(message: Message, number: int, value: int) -> None:
    field = message.one(number)
    if field is None:
        message.add_varint(number, value)
    else:
        field.set_varint(value)


def _set_bytes(message: Message, number: int, value: bytes) -> None:
    field = message.one(number)
    if field is None:
        message.add_bytes(number, value)
    else:
        field.set_bytes(value)


def _pack_varints(values: list[int]) -> bytes:
    return b"".join(encode_varint(value) for value in values)


def _info_references(obj: LocatedObject) -> list[int]:
    result: list[int] = []
    for field in obj.info.message.get(5):
        result.extend(unpack_packed_varints(bytes(field.value)))
    return result


def _remap_nested_references(
    message: Message,
    object_identifiers: dict[int, int],
    data_identifiers: dict[int, int] | None = None,
) -> bool:
    """Remap embedded TSP.Reference/DataReference messages recursively."""
    changed = False
    data_identifiers = data_identifiers or {}
    for field in message.fields:
        if field.wire_type != 2:
            continue
        try:
            child = Message.parse(bytes(field.value))
        except ProtobufError:
            continue
        first = child.one(1)
        reference_shape = (
            first is not None
            and first.wire_type == 0
            and all(item.wire_type == 0 and item.number in (1, 2, 3) for item in child.fields)
        )
        if reference_shape and int(first.value) in object_identifiers:
            first.set_varint(object_identifiers[int(first.value)])
            field.set_bytes(child.encode())
            changed = True
            continue
        if reference_shape and int(first.value) in data_identifiers:
            first.set_varint(data_identifiers[int(first.value)])
            field.set_bytes(child.encode())
            changed = True
            continue
        if _remap_nested_references(child, object_identifiers, data_identifiers):
            field.set_bytes(child.encode())
            changed = True
    return changed


def _remap_message_info(
    info: Message,
    object_identifiers: dict[int, int],
    data_identifiers: dict[int, int] | None = None,
) -> None:
    data_identifiers = data_identifiers or {}
    for field in info.get(5):
        values = unpack_packed_varints(bytes(field.value))
        field.set_bytes(_pack_varints([object_identifiers.get(value, value) for value in values]))
    for field in info.get(6):
        values = unpack_packed_varints(bytes(field.value))
        field.set_bytes(_pack_varints([data_identifiers.get(value, value) for value in values]))


def remap_payload_data_references(
    obj: LocatedObject, data_identifiers: dict[int, int]
) -> None:
    """Update data references in an already-cloned payload and MessageInfo."""
    _remap_nested_references(obj.message, {}, data_identifiers)
    _remap_message_info(obj.info.message, {}, data_identifiers)


def _clone_segment(
    source: LocatedObject,
    identifier: int,
    object_identifiers: dict[int, int],
) -> ArchiveSegment:
    if len(source.segment.infos) != 1:
        raise ValueError("component graph templates must use one-message archive segments")
    payload = Message.parse(source.message.encode())
    _remap_nested_references(payload, object_identifiers)

    header = Message.parse(source.segment.header.encode())
    header_identifier = header.one(1)
    if header_identifier is None:
        raise ValueError("component graph ArchiveInfo lacks an identifier")
    header_identifier.set_varint(identifier)
    info_fields = header.get(2)
    if len(info_fields) != 1:
        raise ValueError("component graph ArchiveInfo must contain one MessageInfo")
    info_field = info_fields[0]
    info_message = Message.parse(bytes(info_field.value))
    _remap_message_info(info_message, object_identifiers)
    length = info_message.one(3)
    type_field = info_message.one(1)
    if length is None or type_field is None:
        raise ValueError("component graph MessageInfo is incomplete")
    info = MessageInfo(info_field, info_message, int(type_field.value), int(length.value))
    info.update_length(len(payload.encode()))
    return ArchiveSegment(header, b"", identifier, [info], [payload], [b""])


def _component_records(package: Message) -> dict[int, tuple[object, Message]]:
    result: dict[int, tuple[object, Message]] = {}
    for field in package.get(PACKAGE_COMPONENTS):
        component = Message.parse(bytes(field.value))
        identifier = component.one(COMPONENT_IDENTIFIER)
        if identifier is not None:
            result[int(identifier.value)] = (field, component)
    return result


def _component_for_filename(
    filename: str, components: dict[int, tuple[object, Message]]
) -> int | None:
    locator = filename.removeprefix("Index/").removesuffix(".iwa")
    for identifier, (_, component) in components.items():
        if component_name(component) == locator:
            return identifier
    return None


def _remap_external_reference(
    reference: Message,
    object_identifiers: dict[int, int],
    component_identifiers: dict[int, int],
) -> bool:
    changed = False
    component = reference.one(1)
    if component is not None and int(component.value) in component_identifiers:
        component.set_varint(component_identifiers[int(component.value)])
        changed = True
    obj = reference.one(2)
    if obj is not None and int(obj.value) in object_identifiers:
        obj.set_varint(object_identifiers[int(obj.value)])
        changed = True
    return changed


def _append_external_reference(component: Message, reference: Message) -> None:
    encoded = reference.encode()
    if all(bytes(field.value) != encoded for field in component.get(COMPONENT_EXTERNAL_REFERENCES)):
        component.add_bytes(COMPONENT_EXTERNAL_REFERENCES, encoded)


def clone_object_graph(
    document: PagesDocument,
    root_identifier: int,
    *,
    include,
) -> GraphClone:
    """Clone the reference closure selected by ``include``.

    ``include`` receives each referenced :class:`LocatedObject`.  It is used
    to retain shared styles while selecting all objects owned by the template
    table or drawable.
    """
    source_objects = document.objects()
    root = source_objects.get(root_identifier)
    if root is None:
        raise KeyError(f"component graph root {root_identifier} was not found")

    selected: dict[int, LocatedObject] = {}
    queue = [root]
    while queue:
        obj = queue.pop(0)
        identifier = obj.segment.identifier
        if identifier in selected:
            continue
        selected[identifier] = obj
        for reference in _info_references(obj):
            candidate = source_objects.get(reference)
            if candidate is not None and include(candidate):
                queue.append(candidate)

    object_identifiers = {
        old: document.allocate_object_identifier() for old in sorted(selected)
    }
    package = document.package_metadata()
    components = _component_records(package.message)
    standalone_components: dict[int, int] = {}
    for old, obj in selected.items():
        component_id = _component_for_filename(obj.filename, components)
        if component_id == old:
            standalone_components[old] = object_identifiers[old]

    # Clone standalone component records first so their new IWA locators are
    # available when archive segments are placed.
    new_locators: dict[int, str] = {}
    for old_component, new_component in standalone_components.items():
        source_component = components[old_component][1]
        component = Message.parse(source_component.encode())
        _set_varint(component, COMPONENT_IDENTIFIER, new_component)
        preferred = component.one(COMPONENT_PREFERRED_LOCATOR)
        if preferred is None:
            raise ValueError(f"component {old_component} has no preferred locator")
        base = bytes(preferred.value).decode("utf-8")
        locator = f"{base}-{new_component}-2"
        _set_bytes(component, COMPONENT_LOCATOR, locator.encode("utf-8"))
        for field in component.get(COMPONENT_EXTERNAL_REFERENCES):
            reference = Message.parse(bytes(field.value))
            _remap_external_reference(reference, object_identifiers, standalone_components)
            field.set_bytes(reference.encode())
        for field in component.get(COMPONENT_OBJECT_UUID_MAP):
            entry = Message.parse(bytes(field.value))
            identifier = entry.one(1)
            if identifier is not None and int(identifier.value) in object_identifiers:
                identifier.set_varint(object_identifiers[int(identifier.value)])
                field.set_bytes(entry.encode())
        package.message.add_bytes(PACKAGE_COMPONENTS, component.encode())
        new_locators[old_component] = locator

    cloned: dict[int, LocatedObject] = {}
    for old, source in selected.items():
        new = object_identifiers[old]
        segment = _clone_segment(source, new, object_identifiers)
        if old in standalone_components:
            filename = "Index/" + new_locators[old] + ".iwa"
            document.entries.append(
                StoredEntry(ZipInfo(filename), IWAFile([segment], []))
            )
        else:
            filename = source.filename
            document.iwa_files[filename].segments.append(segment)
        cloned[new] = LocatedObject(
            filename, segment, segment.infos[0], segment.payloads[0]
        )

    # Mirror cross-component links from existing owning components. Links in
    # newly cloned standalone records were handled above.
    for component_id, (raw_component, source_component) in components.items():
        if component_id in standalone_components:
            continue
        component = Message.parse(bytes(raw_component.value))
        for raw_reference in source_component.get(COMPONENT_EXTERNAL_REFERENCES):
            reference = Message.parse(bytes(raw_reference.value))
            if not _remap_external_reference(
                reference, object_identifiers, standalone_components
            ):
                continue
            _append_external_reference(component, reference)
        raw_component.set_bytes(component.encode())

    # Existing components use an explicit UUID map only for addressable top
    # objects. Mirror precisely the source map's membership.
    revision = package_revision_identifier(package.message)
    for component_id, (raw_component, source_component) in components.items():
        if component_id in standalone_components:
            continue
        registered = object_uuid_map(source_component)
        locator = component_name(source_component)
        for old in selected:
            if old not in registered:
                continue
            register_component_object(
                package.message,
                locator,
                object_identifiers[old],
                uuid_seed=f"python-pages:{revision}:clone:{old}:{object_identifiers[old]}",
            )

    return GraphClone(
        cloned[object_identifiers[root_identifier]],
        object_identifiers,
        standalone_components,
    )


def replace_uuid_identities(message: Message, *, seed: str) -> None:
    """Give cloned table UUID/CFUUID identities deterministic fresh values."""
    uuid_pairs: dict[tuple[int, int], tuple[int, int]] = {}
    cfuuid_parts: dict[tuple[int, int, int, int], tuple[int, int, int, int]] = {}

    def visit(current: Message, path: str) -> None:
        fields = current.fields
        if (
            len(fields) == 2
            and {field.number for field in fields} == {1, 2}
            and all(field.wire_type == 0 for field in fields)
        ):
            first, second = current.one(1), current.one(2)
            key = (int(first.value), int(second.value))
            if min(key) > 0xFFFFFFFF:
                replacement = uuid_pairs.get(key)
                if replacement is None:
                    generated = uuid.uuid5(uuid.NAMESPACE_URL, f"{seed}:uuid:{key}")
                    replacement = (
                        generated.int >> 64,
                        generated.int & ((1 << 64) - 1),
                    )
                    uuid_pairs[key] = replacement
                first.set_varint(replacement[0])
                second.set_varint(replacement[1])
                return
        if (
            len(fields) == 4
            and {field.number for field in fields} == {2, 3, 4, 5}
            and all(field.wire_type == 0 for field in fields)
        ):
            key = tuple(int(current.one(number).value) for number in (2, 3, 4, 5))
            replacement = cfuuid_parts.get(key)
            if replacement is None:
                raw = uuid.uuid5(uuid.NAMESPACE_URL, f"{seed}:cfuuid:{key}").bytes
                replacement = tuple(
                    int.from_bytes(raw[offset : offset + 4], "big")
                    for offset in range(0, 16, 4)
                )
                cfuuid_parts[key] = replacement
            for number, value in zip((2, 3, 4, 5), replacement):
                current.one(number).set_varint(value)
            return
        for index, field in enumerate(fields):
            if field.wire_type != 2:
                continue
            try:
                child = Message.parse(bytes(field.value))
            except ProtobufError:
                continue
            before = child.encode()
            visit(child, f"{path}.{field.number}[{index}]")
            after = child.encode()
            if after != before:
                field.set_bytes(after)

    visit(message, "root")


def append_attachment_run(
    storage: LocatedObject, position_utf16: int, attachment_identifier: int
) -> None:
    """Add an attachment boundary to StorageArchive field 9."""
    field = storage.message.one(9)
    if field is None:
        field = storage.message.add_bytes(9, b"")
    runs = parse_attribute_table(bytes(field.value))
    if any(run.character_index == position_utf16 for run in runs):
        raise ValueError(f"attachment boundary already exists at UTF-16 {position_utf16}")
    runs.append(AttributeRun(position_utf16, attachment_identifier))
    runs.sort(key=lambda run: run.character_index)
    field.set_bytes(encode_attribute_table(runs))
    add_object_reference(storage.info, attachment_identifier)
