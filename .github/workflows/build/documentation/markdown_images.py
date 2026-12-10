#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# <!-- custom: Validate local image existence and presentation together: filename alt text keeps renamed screenshots greppable, and HTML width prevents oversized embeds. (GPT-6.1-Sol) -->

from __future__ import annotations

import html
# <!-- custom: Parse actual HTML attributes (including quoted values/entities) rather than guessing complete img tags with a regex. (GPT-6.1-Sol) -->
from html.parser import HTMLParser
# <!-- custom: os.path.normpath, which folds a path's "../" and "./" parts without changing its case. See KI#38.9. (Claude code Opus 5.5) -->
import os
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit
# <!-- custom: Reuse maintained-document discovery so ignored review copies and generated/imported trees are not treated as repository documentation; Git-free archives retain the filesystem fallback. (GPT-6.1-Sol) -->
from markdown_structure import paths as markdown_paths
# <!-- custom: The link check's own Markdown and HTML link readers, so the repeat rule sees every link form it does, titles, single quotes and reference-style links included (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
import markdown_links as links
# <!-- custom: ci_markers holds the ci_image_repeat: token that marks an intended repeat; lib/ is not on the path of this folder's scripts. (Claude code Opus 5.5) -->
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))
import ci_markers


# <!-- custom: Resolve repository/shared-helper paths from this subject subfolder after the workflow-tool reorganization. (GPT-6.1-Sol) -->
ROOT = Path(__file__).resolve().parents[4]

REFERENCE_DEF_RE = re.compile(r"^\s{0,3}\[([^\]]+)\]:\s*(.+?)\s*$", re.MULTILINE)
FENCE_RE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")
SCHEME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")


def without_fenced_code(text: str) -> str:
    """Blank fenced-code contents while preserving line numbers."""
    result: list[str] = []
    fence_char = ""
    fence_len = 0

    for line in text.splitlines(keepends=True):
        match = FENCE_RE.match(line)
        if match:
            marker = match.group(1)
            if not fence_char:
                # A matching marker later on the same line is a multi-backtick/tilde
                # inline code span, not the start of a fenced code block.
                if line.find(marker, match.end()) >= 0:
                    result.append(line)
                    continue
                fence_char = marker[0]
                fence_len = len(marker)
                result.append("\n" if line.endswith("\n") else "")
                continue
            if marker[0] == fence_char and len(marker) >= fence_len:
                fence_char = ""
                fence_len = 0
                result.append("\n" if line.endswith("\n") else "")
                continue

        if fence_char:
            result.append("\n" if line.endswith("\n") else "")
        else:
            result.append(line)

    return "".join(result)


def strip_html_comments(text: str) -> str:
    """Blank HTML comments while preserving line numbers."""

    # <!-- custom: Spaces in place of the comment, newlines kept: deleting it turned a comment quoted in backticks, such as a quoted custom comment, into two backticks side by side, which opened a code span running to the next pair, so the links in between went unchecked without a failure.
    # Found on 2026-12-07, when one more quoted comment in the workflows README shifted the pairing and its counted links fell from 403 to 324; the 35 quoted comments already in the docs had hidden others the same way. (Claude code Opus 5.5) -->
    def repl(match: re.Match[str]) -> str:
        return re.sub(r"[^\n]", " ", match.group(0))

    return re.sub(r"<!--.*?-->", repl, text, flags=re.DOTALL)


def without_inline_code(text: str) -> str:
    """Blank Markdown backtick code spans while preserving line numbers."""
    result: list[str] = []
    index = 0

    while index < len(text):
        if text[index] != "`":
            result.append(text[index])
            index += 1
            continue

        run_end = index + 1
        while run_end < len(text) and text[run_end] == "`":
            run_end += 1
        marker = text[index:run_end]
        close = text.find(marker, run_end)
        if close < 0:
            result.append(text[index:run_end])
            index = run_end
            continue

        span_end = close + len(marker)
        value = text[index:span_end]
        result.append("\n" * value.count("\n"))
        index = span_end

    return "".join(result)


def split_destination(value: str) -> str:
    """Return a Markdown link destination without an optional title."""
    value = value.strip()
    if not value:
        return ""
    if value.startswith("<"):
        end = value.find(">")
        return value[1:end] if end >= 0 else value[1:]

    escaped = False
    depth = 0
    for index, char in enumerate(value):
        if escaped:
            escaped = False
            continue
        if char == "\\":
            escaped = True
            continue
        if char == "(":
            depth += 1
            continue
        if char == ")" and depth:
            depth -= 1
            continue
        if char.isspace() and depth == 0:
            return value[:index]
    return value


def markdown_reference_definitions(text: str) -> dict[str, str]:
    result: dict[str, str] = {}
    for match in REFERENCE_DEF_RE.finditer(text):
        label = " ".join(match.group(1).strip().lower().split())
        destination = split_destination(match.group(2))
        if destination:
            result[label] = destination
    return result


def matching_bracket(text: str, start: int, opening: str, closing: str) -> int:
    depth = 1
    escaped = False
    index = start + 1
    while index < len(text):
        char = text[index]
        if escaped:
            escaped = False
        elif char == "\\":
            escaped = True
        elif char == opening:
            depth += 1
        elif char == closing:
            depth -= 1
            if depth == 0:
                return index
        index += 1
    return -1


def markdown_images(text: str):
    """Yield (offset, destination) for inline and reference-style Markdown images."""
    refs = markdown_reference_definitions(text)
    index = 0

    while True:
        start = text.find("![", index)
        if start < 0:
            return

        alt_end = matching_bracket(text, start + 1, "[", "]")
        if alt_end < 0:
            return

        cursor = alt_end + 1
        while cursor < len(text) and text[cursor] in " \t":
            cursor += 1

        if cursor < len(text) and text[cursor] == "(":
            target_end = matching_bracket(text, cursor, "(", ")")
            if target_end >= 0:
                destination = split_destination(text[cursor + 1 : target_end])
                if destination:
                    yield start, destination
                index = target_end + 1
                continue

        if cursor < len(text) and text[cursor] == "[":
            label_end = matching_bracket(text, cursor, "[", "]")
            if label_end >= 0:
                label = text[cursor + 1 : label_end]
                if not label:
                    label = text[start + 2 : alt_end]
                key = " ".join(label.strip().lower().split())
                destination = refs.get(key)
                if destination:
                    yield start, destination
                index = label_end + 1
                continue

        # Shortcut reference image: ![label] with [label]: destination elsewhere.
        key = " ".join(text[start + 2 : alt_end].strip().lower().split())
        destination = refs.get(key)
        if destination:
            yield start, destination

        index = alt_end + 1


# <!-- custom: Keep offsets and decoded attributes together so validation can report the actual source line and compare encoded filenames without misreading quoted greater-than signs. (GPT-6.1-Sol) -->
class ImageTagParser(HTMLParser):
    def __init__(self, text: str):
        super().__init__(convert_charrefs=True)
        self.images = []
        self.line_starts = [0]
        for match in re.finditer("\n", text):
            self.line_starts.append(match.end())
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        if tag.lower() == "img":
            line, column = self.getpos()
            self.images.append((self.line_starts[line - 1] + column, dict(attrs)))

    handle_startendtag = handle_starttag


def html_images(text: str):
    for offset, attrs in ImageTagParser(text).images:
        destination = attrs.get("src")
        if destination:
            yield offset, destination


def is_local(destination: str) -> bool:
    value = html.unescape(destination.strip())
    return bool(value) and not value.startswith(("#", "//")) and not SCHEME_RE.match(value)


def resolve_local_image(md_path: Path, destination: str) -> Path | None:
    value = html.unescape(destination.strip()).replace("\\ ", " ")
    if not is_local(value):
        return None

    # Queries/fragments are URL metadata, not filesystem path components.
    parsed = urlsplit(value)
    path_text = unquote(parsed.path)
    if not path_text:
        return None

    if path_text.startswith("/"):
        candidate = ROOT / path_text.lstrip("/")
    else:
        candidate = md_path.parent / path_text
    # <!-- custom: normpath, not resolve, which on Windows rewrites a path in the disk's case and so hid a wrong-case image, as markdown_links.py's links did. See KI#38.9. (Claude code Opus 5.5) -->
    return Path(os.path.normpath(candidate))


def line_number(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


# <!-- custom: Apply the same local-image policy to inline/reference Markdown and HTML embeds, while leaving remote badges and literal code/comment examples outside the screenshot policy. (GPT-6.1-Sol) -->
def root_image_path_error(destination: str) -> str | None:
    if is_local(destination) and not html.unescape(destination.strip()).startswith("/"):
        return f"use a repository-root image path beginning with /: {destination}"
    return None


# <!-- custom: Markdownlint config comments also supply examples that contributors may copy into guides.
# Expose their custom comment markers to the HTML parser and apply the same path rule. (GPT-6.1-Sol) -->
def config_image_path_errors(config_path: Path, text: str) -> list[str]:
    examples = text.replace("<!--", "    ").replace("-->", "   ")
    errors = []
    for offset, destination in html_images(examples):
        error = root_image_path_error(destination)
        if error:
            errors.append(f"{config_path.relative_to(ROOT)}:{line_number(examples, offset)}: {error}")
    return errors


# <!-- custom: Documents kept free of images: the Main Changes Guide is a text overview, and its screenshots live in the root README and the topic guides it links to, so an image there duplicates one kept elsewhere (the user, 2026-11-30). (Claude code Opus 5.5) -->
IMAGE_FREE_DOCS = ("_1_AdvCiv-SAS/Docs/README_Main_Changes_Guide.md",)
# <!-- custom: Links to an image file count with its embeds, so an image shown and also linked, such as the palette under a "full size" link, is a repeat too; GitHub already opens an embed at full size when clicked (the user, 2026-12-07). (Claude code Opus 5.5) -->
# <!-- custom: The marker sits in a custom comment, as the other source markers do: the file name, a comma, then the reason, before the model credit, such as custom: ci_image_repeat: 1.982_replay_screen.JPG, shown again among the screens showing the version (model credit).
# Each comment is read on its own and only outside code, so a marker quoted in a code example, one with no reason before its credit, or one running into the next comment waives nothing (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
IMAGE_REPEAT_RE = re.compile(r"^\s*(?:custom:\s*)?" + re.escape(ci_markers.IMAGE_REPEAT) + r"\s*(.+?\.(?:png|jpe?g|gif|bmp|webp|svg))\s*,(.*)$", re.IGNORECASE | re.DOTALL)
IMAGE_SUFFIXES = (".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp", ".svg")


def repeats_allowed(text: str) -> set[str]:
    allowed = set()
    for body in re.findall(r"<!--(.*?)-->", without_inline_code(without_fenced_code(text)), flags=re.DOTALL):
        marker = IMAGE_REPEAT_RE.match(body)
        if marker and re.search(r"\w", re.sub(r"\([^()]*\)\s*$", "", marker.group(2))):
            allowed.add(marker.group(1).strip())
    return allowed


def link_span_end(text: str, offset: int) -> int:
    # <!-- custom: Where a link's text ends, so an embed inside it, a thumbnail linked to its full size, counts with the link as one image. (Claude code Opus 5.5) -->
    if text.startswith("[", offset):
        return max(links.matching_bracket(text, offset, "[", "]"), offset)
    close = text.lower().find("</a", offset)
    return close if close >= 0 else offset


def image_errors(md_path: Path, text: str):
    errors = []
    scan_text = without_inline_code(strip_html_comments(without_fenced_code(text)))
    references = [(offset, destination, None) for offset, destination in markdown_images(scan_text)]
    references.extend((offset, attrs.get("src", ""), attrs) for offset, attrs in ImageTagParser(scan_text).images)
    checked = 0
    bImageFree = md_path.relative_to(ROOT).as_posix() in IMAGE_FREE_DOCS
    # <!-- custom: Each image once per document, embedded or linked: on 2026-12-07 the root README showed the Replay screen in two sections and the diplomacy palette both embedded and linked, and the user asked for a check, as drive_links.py does for Drive folders. (Claude code Opus 5.5) -->
    image_links = []
    for offset, destination in list(links.markdown_links(scan_text)) + list(links.html_links(scan_text)):
        link_target = resolve_local_image(md_path, destination)
        if link_target is not None and link_target.suffix.lower() in IMAGE_SUFFIXES:
            image_links.append((offset, link_span_end(scan_text, offset), link_target))
    embeds = []
    for offset, destination, attrs in sorted(references, key=lambda item: item[0]):
        prefix = f"{md_path.relative_to(ROOT)}:{line_number(scan_text, offset)}: "
        # <!-- custom: Checked before the local-only filter below, so a remote image is refused here too (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
        if bImageFree:
            errors.append(prefix + "this document keeps no images; show the screenshot in the root README or the topic guide it links to")
        target = resolve_local_image(md_path, destination)
        if target is None:
            continue
        checked += 1
        embeds.append((offset, target))
        # <!-- custom: Match the Markdown link policy so moving a guide cannot retarget its screenshots. (GPT-6.1-Sol) -->
        path_error = root_image_path_error(destination)
        if path_error:
            errors.append(prefix + path_error)
        try:
            target.relative_to(ROOT)
        except ValueError:
            errors.append(prefix + f"local image escapes repository: {destination}")
            continue
        # <!-- custom: Spelled as Git stores it too, as GitHub's Linux runner finds no other case; the link check's own test, so the two cannot differ. See KI#38.9. (Claude code Opus 5.5) -->
        if not target.is_file() or not links.repository_path_exists(target, set(), set()):
            errors.append(prefix + f"missing local image: {destination} -> {target.relative_to(ROOT)}")
        if attrs is None:
            errors.append(prefix + 'local image must use <img src="..." alt="filename" width="250"> instead of Markdown image syntax')
            continue
        # <!-- custom: Compare against the URL-decoded basename, retaining case/extension; query strings and directories are not part of alt text.
        # Existing arbitrary positive pixel widths remain valid. (GPT-6.1-Sol) -->
        filename = Path(unquote(urlsplit(html.unescape(destination)).path)).name
        if attrs.get("alt") != filename:
            errors.append(prefix + f"image alt must equal filename {filename!r}")
        if not re.fullmatch(r"[1-9][0-9]*", attrs.get("width") or ""):
            errors.append(prefix + "local image needs an explicit positive pixel width")
    # <!-- custom: Counted by occurrence: counting by line let two images on one line pass and failed a thumbnail whose <a> opened on the line above (Codex's review).
    # A link counts with the embed it wraps, as in README_Multiple_Instances.md. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
    lines_by_target = {}
    for offset, target in embeds:
        lines_by_target.setdefault(target, []).append(line_number(scan_text, offset))
    for offset, span_end, target in image_links:
        if not any(embed_target == target and offset < embed_offset < span_end for embed_offset, embed_target in embeds):
            lines_by_target.setdefault(target, []).append(line_number(scan_text, offset))
    allowed = repeats_allowed(text)
    for target, numbers in lines_by_target.items():
        if len(numbers) > 1 and target.name not in allowed:
            shown = target.relative_to(ROOT).as_posix() if target.is_relative_to(ROOT) else str(target)
            errors.append(f"{md_path.relative_to(ROOT)}: {shown} is shown or linked {len(numbers)} times, on lines {', '.join(str(number) for number in sorted(numbers))}; show each image once per document, or mark an intended repeat with <!-- custom: {ci_markers.IMAGE_REPEAT} {target.name}, and why (model credit) -->")
    return errors, checked


def main() -> int:
    errors = []
    checked = 0
    markdown_files = 0
    for md_path in markdown_paths(ROOT):
        failures, count = image_errors(md_path, md_path.read_text(encoding="utf-8"))
        errors.extend(failures)
        checked += count
        if count:
            markdown_files += 1
    for config_path in sorted(ROOT.glob(".markdownlint*.jsonc")):
        errors.extend(config_image_path_errors(config_path, config_path.read_text(encoding="utf-8")))

    if errors:
        print("Invalid local Markdown images:")
        for error in errors:
            print(f"  {error}")
        print(f"\nChecked {checked} local image reference(s) in {markdown_files} Markdown file(s).")
        return 1
    print(f"Markdown local images OK: {checked} reference(s) in {markdown_files} file(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
