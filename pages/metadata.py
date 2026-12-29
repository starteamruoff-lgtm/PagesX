"""Minimal TSP.PackageMetadata mutation for registering new component objects."""

from __future__ import annotations

import uuid

from .protobuf import Message

TYPE_PACKAGE_METADATA = 11006

PACKAGE_LAST_OBJECT_IDENTIFIER = 1
PACKAGE_REVISION = 2
PACKAGE_COMPONENTS = 3

COMPONENT_IDENTIFIER = 1
COMPONENT_PREFERRED_LOCATOR = 2
COMPONENT_LOCATOR = 3
COMPONENT_EXTERNAL_REFERENCES = 6
COMPONENT_OBJECT_UUID_MAP = 11


def component_name(component: Message) -> str:
    locator = component.one(COMPONENT_LOCATOR) or component.one(COMPONENT_PREFERRED_LOCATOR)
    return bytes(locator.value).decode("utf-8") if locator is not None else ""


def object_uuid_map(component: Message) -> dict[int, tuple[int, int]]:
    result: dict[int, tuple[int, int]] = {}
    for raw in component.get(COMPONENT_OBJECT_UUID_MAP):
        entry = Message.parse(bytes(raw.value))
        identifier = entry.one(1)
        uuid_field = entry.one(2)
        if identifier is None or uuid_field is None:
            continue
        uuid_message = Message.parse(bytes(uuid_field.value))
        first, second = uuid_message.one(1), uuid_message.one(2)
        if first is not None and second is not None:
            result[int(identifier.value)] = (int(first.value), int(second.value))
    return result


def package_revision_identifier(package: Message) -> str:
    field = package.one(PACKAGE_REVISION)
    if field is None:
        return "unknown-document"
    revision = Message.parse(bytes(field.value))
    identifier = revision.one(2)
    return bytes(identifier.value).decode("utf-8", "replace") if identifier else "unknown-document"


def register_component_object(
    package: Message,
    component_locator: str,
    identifier: int,
    *,
    uuid_seed: str,
) -> tuple[str, int]:
    """Add an object UUID entry and return its RFC UUID and component ID."""
    selected_field = None
    selected = None
    for field in package.get(PACKAGE_COMPONENTS):
        component = Message.parse(bytes(field.value))
        if component_name(component) == component_locator:
            selected_field, selected = field, component
            break
    if selected_field is None or selected is None:
        raise ValueError(f"PackageMetadata has no component {component_locator!r}")
    if identifier in object_uuid_map(selected):
        raise ValueError(f"object {identifier} is already registered in {component_locator}")

    generated = uuid.uuid5(uuid.NAMESPACE_URL, uuid_seed)
    uuid_message = Message()
    uuid_message.add_varint(1, generated.int >> 64)
    uuid_message.add_varint(2, generated.int & ((1 << 64) - 1))
    entry = Message()
    entry.add_varint(1, identifier)
    entry.add_bytes(2, uuid_message.encode())
    selected.add_bytes(COMPONENT_OBJECT_UUID_MAP, entry.encode())
    selected_field.set_bytes(selected.encode())
    component_id = selected.one(COMPONENT_IDENTIFIER)
    if component_id is None:
        raise ValueError(f"component {component_locator!r} has no identifier")
    return str(generated), int(component_id.value)


def register_external_reference(
    package: Message,
    source_component_locator: str,
    target_component_identifier: int,
    target_object_identifier: int,
) -> None:
    """Register a strong cross-component object reference if it is absent."""
    selected_field = None
    selected = None
    for field in package.get(PACKAGE_COMPONENTS):
        component = Message.parse(bytes(field.value))
        if component_name(component) == source_component_locator:
            selected_field, selected = field, component
            break
    if selected_field is None or selected is None:
        raise ValueError(f"PackageMetadata has no component {source_component_locator!r}")
    for raw in selected.get(COMPONENT_EXTERNAL_REFERENCES):
        reference = Message.parse(bytes(raw.value))
        component = reference.one(1)
        obj = reference.one(2)
        if (
            component is not None
            and obj is not None
            and int(component.value) == target_component_identifier
            and int(obj.value) == target_object_identifier
        ):
            return
    reference = Message()
    reference.add_varint(1, target_component_identifier)
    reference.add_varint(2, target_object_identifier)
    selected.add_bytes(COMPONENT_EXTERNAL_REFERENCES, reference.encode())
    selected_field.set_bytes(selected.encode())
