"""python-docx-shaped core properties stored as an explicit Pages extension."""

from __future__ import annotations

import datetime as dt
import plistlib

from .pages import PagesDocument


CORE_PROPERTIES_MEMBER = "Metadata/PythonPagesCoreProperties.plist"
LEGACY_CORE_PROPERTIES_MEMBER = "Metadata/IWALabCoreProperties.plist"
_STRING_PROPERTIES = (
    "author",
    "category",
    "comments",
    "content_status",
    "identifier",
    "keywords",
    "language",
    "last_modified_by",
    "subject",
    "title",
    "version",
)
_DATE_PROPERTIES = ("created", "last_printed", "modified")


class CoreProperties:
    """Dublin Core facade for concepts Pages does not natively archive.

    Values live in a namespaced package member so native Pages metadata is not
    overloaded with meanings its schema does not define.
    """

    def __init__(self, package: PagesDocument):
        self._package = package
        raw = package.package_data(CORE_PROPERTIES_MEMBER)
        if raw is None:
            # Read documents produced before the project was renamed. New
            # writes always use the python-pages namespace above.
            raw = package.package_data(LEGACY_CORE_PROPERTIES_MEMBER)
        if raw is None:
            self._values: dict[str, str | int] = {}
            return
        parsed = plistlib.loads(raw)
        if not isinstance(parsed, dict) or parsed.get("formatVersion") != 1:
            raise ValueError("unsupported python-pages core-properties format")
        values = parsed.get("properties", {})
        if not isinstance(values, dict):
            raise ValueError("invalid python-pages core-properties payload")
        self._values = dict(values)

    def _save(self) -> None:
        payload = {"formatVersion": 1, "properties": self._values}
        self._package.set_package_data(
            CORE_PROPERTIES_MEMBER,
            plistlib.dumps(payload, fmt=plistlib.FMT_XML, sort_keys=True),
        )

    def _string(self, name: str) -> str:
        value = self._values.get(name, "")
        return value if isinstance(value, str) else ""

    def _set_string(self, name: str, value: str) -> None:
        if not isinstance(value, str):
            raise TypeError(f"{name} must be a string")
        if len(value) > 255:
            raise ValueError(f"{name} must not exceed 255 characters")
        self._values[name] = value
        self._save()

    def _date(self, name: str) -> dt.datetime | None:
        value = self._values.get(name)
        if not isinstance(value, str):
            return None
        try:
            return dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return None

    def _set_date(self, name: str, value: dt.datetime | None) -> None:
        if value is None:
            self._values.pop(name, None)
            self._save()
            return
        if not isinstance(value, dt.datetime):
            raise TypeError(f"{name} must be a datetime or None")
        if value.tzinfo is None:
            value = value.replace(tzinfo=dt.timezone.utc)
        else:
            value = value.astimezone(dt.timezone.utc)
        self._values[name] = value.replace(microsecond=0).isoformat().replace("+00:00", "Z")
        self._save()

    @property
    def revision(self) -> int:
        value = self._values.get("revision", 0)
        return value if isinstance(value, int) and value >= 0 else 0

    @revision.setter
    def revision(self, value: int) -> None:
        if not isinstance(value, int) or isinstance(value, bool) or value < 1:
            raise ValueError(f"revision property requires positive int, got {value!r}")
        self._values["revision"] = value
        self._save()


def _string_property(name: str):
    return property(
        lambda self: self._string(name),
        lambda self, value: self._set_string(name, value),
    )


def _date_property(name: str):
    return property(
        lambda self: self._date(name),
        lambda self, value: self._set_date(name, value),
    )


for _name in _STRING_PROPERTIES:
    setattr(CoreProperties, _name, _string_property(_name))
for _name in _DATE_PROPERTIES:
    setattr(CoreProperties, _name, _date_property(_name))
