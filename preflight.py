"""Offline inventory for a PDF batch. Emits one JSON document to stdout."""

import argparse
import hashlib
import json
import sys
import tempfile
from pathlib import Path

import pymupdf


def inventory(root):
    summaries = []
    by_digest = {}
    candidates = sorted(
        path for path in root.rglob("*")
        if path.suffix.lower() == ".pdf" and not path.is_symlink() and path.is_file()
    )
    for path in candidates:
        item = {"path": path.relative_to(root).as_posix()}
        try:
            with path.open("rb") as source:
                digest = hashlib.file_digest(source, "sha256").hexdigest()
            item["sha256"] = digest
            if digest in by_digest:
                item.update(state="duplicate", original=by_digest[digest]["path"])
            else:
                with pymupdf.open(path) as document:
                    if not document.is_pdf:
                        item["state"] = "invalid"
                    elif document.needs_pass:
                        item["state"] = "encrypted"
                    else:
                        item.update(state="ready", pages=document.page_count)
                by_digest[digest] = item
        except (OSError, RuntimeError, ValueError) as error:
            item.update(state="error", error_type=type(error).__name__)
        summaries.append(item)
    return {
        "input_count": len(summaries),
        "unique_readable_pages": sum(item.get("pages", 0) for item in summaries),
        "files": summaries,
    }


def run_demo():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        with pymupdf.open() as doc:
            page = doc.new_page()
            page.insert_text((72, 100), "Synthetic example - 2027E EPS: 2.40")
            doc.save(root / "example.pdf")
        (root / "example-copy.PDF").write_bytes((root / "example.pdf").read_bytes())
        return inventory(root)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--input", type=Path, help="local input directory")
    group.add_argument("--demo", action="store_true", help="generate a temporary synthetic batch")
    args = parser.parse_args()
    if args.input is not None and not args.input.is_dir():
        parser.error("input must be an existing directory")
    batch = run_demo() if args.demo else inventory(args.input)
    json.dump(batch, sys.stdout, ensure_ascii=False, indent=2)
    print()


if __name__ == "__main__":
    main()
