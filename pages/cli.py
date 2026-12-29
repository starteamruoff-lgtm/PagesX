from __future__ import annotations

import argparse
import json
from pathlib import Path
from zipfile import ZipFile

from .pages import PagesDocument


def main() -> None:
    parser = argparse.ArgumentParser(prog="python-pages")
    sub = parser.add_subparsers(dest="command", required=True)

    inspect = sub.add_parser("inspect", help="parse and summarize a .pages file")
    inspect.add_argument("input", type=Path)

    bold = sub.add_parser("bold", help="make a body-text substring bold")
    bold.add_argument("input", type=Path)
    bold.add_argument("output", type=Path)
    bold.add_argument("substring")
    bold.add_argument("--occurrence", type=int, default=1)

    args = parser.parse_args()
    document = PagesDocument.load(args.input)
    if args.command == "inspect":
        storage = document.body_storage()
        result = document.validate() | {
            "storage_id": storage.segment.identifier,
            "body_codepoints": len(document.text(storage)),
        }
    else:
        result = document.make_substring_bold(args.substring, occurrence=args.occurrence)
        document.save(args.output)
        with ZipFile(args.output) as archive:
            bad_member = archive.testzip()
        reparsed = PagesDocument.load(args.output)
        result |= reparsed.validate() | {"zip_test": "pass" if bad_member is None else bad_member}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
