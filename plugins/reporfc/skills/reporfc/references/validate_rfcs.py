#!/usr/bin/env python3
"""Validate a RepoRFC registry and its published documents."""

from __future__ import annotations

import argparse
import hashlib
import re
import subprocess
import sys
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


class RFCParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.entries: list[dict[str, str]] = []
        self.ids: list[str] = []
        self.hrefs: list[str] = []
        self._text: list[str] = []
        self._entry_depth = 0
        self._entry: dict[str, str] | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {key: value or "" for key, value in attrs}
        if "id" in values:
            self.ids.append(values["id"])
        if tag == "a" and "href" in values:
            self.hrefs.append(values["href"])
        if tag == "article" and "data-document" in values:
            self._entry = values
            self._entry_depth = 1
            return
        if self._entry is not None:
            self._entry_depth += 1

    def handle_endtag(self, tag: str) -> None:
        if self._entry is None:
            return
        self._entry_depth -= 1
        if self._entry_depth == 0:
            self._entry["text"] = " ".join("".join(self._text).split())
            self.entries.append(self._entry)
            self._entry = None
            self._text = []

    def handle_data(self, data: str) -> None:
        if self._entry is not None:
            self._text.append(data)


@dataclass(frozen=True)
class Problem:
    message: str


ROOT = Path(__file__).resolve().parent.parent
REGISTRY = ROOT / "rfcs" / "index.html"
PUBLISHED_STATUSES = {"published", "superseded", "withdrawn"}
ALLOWED_STATUSES = {"draft", "erratum", *PUBLISHED_STATUSES}
RFC_NUMBER = re.compile(r"\bRFC-(\d{4})\b")
STABLE_DRAFT = re.compile(r"^draft-[a-z0-9]+(?:-[a-z0-9]+)*$")


def resolve_local(base: Path, href: str) -> tuple[Path, str] | None:
    url = urlsplit(href)
    if url.scheme or url.netloc:
        return None
    path = (base / unquote(url.path or ".")).resolve()
    return path, unquote(url.fragment)


def parse(path: Path) -> RFCParser:
    parser = RFCParser()
    parser.feed(path.read_text(encoding="utf-8"))
    parser.close()
    return parser


def validate_immutability(base_ref: str | None) -> list[Problem]:
    if not base_ref:
        return []
    result = subprocess.run(
        [
            "git",
            "diff",
            "--name-status",
            f"{base_ref}...HEAD",
            "--",
            "rfcs/published",
            "rfcs/errata",
        ],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        return [Problem(f"Unable to compare publication history: {result.stderr.strip()}")]

    problems: list[Problem] = []
    for line in result.stdout.splitlines():
        status, path = line.split("\t", 1)
        if status == "A":
            continue
        problems.append(
            Problem(f"Existing published content cannot be changed: {status} {path}")
        )
    return problems


def validate(base_ref: str | None = None) -> list[Problem]:
    problems: list[Problem] = []
    problems.extend(validate_immutability(base_ref))
    if not REGISTRY.is_file():
        return [Problem(f"Missing registry: {REGISTRY}")]

    registry = parse(REGISTRY)
    ids = set(registry.ids)
    if len(ids) != len(registry.ids):
        problems.append(Problem("Registry IDs are not unique."))

    numbers: dict[str, str] = {}
    documents: dict[Path, str] = {}
    for entry in registry.entries:
        entry_id = entry.get("id", "")
        document = entry.get("data-document", "")
        status = entry.get("data-status", "")

        if not entry_id:
            problems.append(Problem(f"Registry entry for {document!r} has no id."))
        if status not in ALLOWED_STATUSES:
            problems.append(Problem(f"{entry_id}: unknown status {status!r}."))

        target = (REGISTRY.parent / document).resolve()
        try:
            target.relative_to(ROOT)
        except ValueError:
            problems.append(Problem(f"{entry_id}: document escapes the repository."))
            continue
        if target in documents:
            problems.append(
                Problem(f"{entry_id}: document duplicates {documents[target]}.")
            )
        documents[target] = entry_id
        if not target.is_file():
            problems.append(Problem(f"{entry_id}: missing {target.relative_to(ROOT)}."))
            continue

        document_parser = parse(target)
        document_text = target.read_text(encoding="utf-8")
        matches = RFC_NUMBER.findall(document_text)
        if status == "draft":
            if not STABLE_DRAFT.fullmatch(entry_id):
                problems.append(
                    Problem(f"{entry_id}: draft IDs must use draft-<stable-id>.")
                )
            if matches:
                problems.append(Problem(f"{entry_id}: drafts must not have RFC numbers."))
        elif status in PUBLISHED_STATUSES:
            if f"rfc-{entry_id.removeprefix('rfc-')}.html" != target.name:
                problems.append(Problem(f"{entry_id}: published path does not match ID."))
            if not matches or entry_id not in document_text.lower():
                problems.append(Problem(f"{entry_id}: published RFC number is missing."))
            checksum = entry.get("data-sha256", "")
            actual = hashlib.sha256(target.read_bytes()).hexdigest()
            if not re.fullmatch(r"[0-9a-f]{64}", checksum):
                problems.append(Problem(f"{entry_id}: missing published SHA-256."))
            elif checksum.lower() != actual:
                problems.append(
                    Problem(f"{entry_id}: checksum is stale; expected {actual}.")
                )
            history_links = [
                href
                for href in document_parser.hrefs
                if urlsplit(href).fragment == entry_id
                and "index.html" in urlsplit(href).path
            ]
            if not history_links:
                problems.append(
                    Problem(f"{entry_id}: published RFC has no registry link.")
                )
        elif status == "erratum":
            if not re.fullmatch(
                r"rfc-\d{4}-erratum-\d{4}", entry_id
            ) or target.name != f"{entry_id}.html":
                problems.append(
                    Problem(f"{entry_id}: erratum ID and path do not agree.")
                )
            checksum = entry.get("data-sha256", "")
            actual = hashlib.sha256(target.read_bytes()).hexdigest()
            if checksum.lower() != actual:
                problems.append(
                    Problem(f"{entry_id}: checksum is stale; expected {actual}.")
                )

        for number in (matches if status != "erratum" else ()):
            if number in numbers and numbers[number] != entry_id:
                problems.append(
                    Problem(
                        f"{entry_id}: RFC-{number} is also assigned to "
                        f"{numbers[number]}."
                    )
                )
            numbers[number] = entry_id

    for directory in ("drafts", "published", "errata"):
        container = REGISTRY.parent / directory
        if not container.exists():
            continue
        for path in container.rglob("*.html"):
            if path.resolve() not in documents:
                problems.append(
            Problem(
                f"Orphan RFC file is not registered: "
                f"{path.relative_to(ROOT)}"
            )
                )

    for base, hrefs in ((REGISTRY.parent, registry.hrefs),):
        for href in hrefs:
            local = resolve_local(base, href)
            if local is None:
                continue
            path, fragment = local
            if not path.is_file():
                problems.append(
                    Problem(f"Broken registry link: {href}")
                )
            elif fragment:
                linked = parse(path)
                if fragment not in linked.ids:
                    problems.append(
                        Problem(f"Missing fragment in registry link: {href}")
                    )

    return problems


if __name__ == "__main__":
    arguments = argparse.ArgumentParser()
    arguments.add_argument(
        "--base-ref",
        help="Git ref whose merge base is used to reject edits to published content.",
    )
    options = arguments.parse_args()
    failures = validate(options.base_ref)
    if failures:
        for failure in failures:
            print(f"ERROR: {failure.message}", file=sys.stderr)
        raise SystemExit(1)
    print("RepoRFC validation passed.")
