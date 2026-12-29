"""Correct Chrome ToUnicode mappings for CJK radicals without changing glyphs."""

import re
import unicodedata
from pypdf import PdfWriter

ALIASES = {"⻅": "见", "⻚": "页", "⻬": "齐", "⻛": "风", "⻔": "门", "⻓": "长"}


def repair_match(match):
    char = chr(int(match[2], 16))
    value = ALIASES.get(
        char, unicodedata.normalize("NFKC", char) if 0x2F00 <= ord(char) <= 0x2FD5 else char
    )
    if value == char:
        return match[0]
    return match[1] + b"<" + value.encode("utf-16-be").hex().upper().encode() + b">"


def repair_range(match):
    # Keep one range record when the correct Unicode values are nonconsecutive.
    first, last, base = (int(part, 16) for part in match.groups())
    if not (0x2E80 <= base <= 0x2FD5):
        return match[0]
    chars = [chr(base + i) for i in range(last - first + 1)]
    dest = [ALIASES.get(c, unicodedata.normalize("NFKC", c)) for c in chars]
    if chars == dest:
        return match[0]
    encoded = b" ".join(b"<" + c.encode("utf-16-be").hex().upper().encode() + b">" for c in dest)
    return b"<" + match[1] + b"> <" + match[2] + b"> [" + encoded + b"]"


def write_pdf(raw, output, author, title):
    writer = PdfWriter(clone_from=raw)
    repaired = 0
    for page in writer.pages:
        for entry in page["/Resources"].get("/Font", {}).values():
            font = entry.get_object()
            if "/ToUnicode" not in font:
                continue
            stream = font["/ToUnicode"].get_object()
            old = stream.get_data()
            new = re.sub(
                rb"^(<[0-9A-Fa-f]+>[ \t]+)<([0-9A-Fa-f]{4})>(?=\r?$)", repair_match, old, flags=re.M
            )
            new = re.sub(
                rb"^<([0-9A-Fa-f]+)>[ \t]+<([0-9A-Fa-f]+)>[ \t]+<([0-9A-Fa-f]{4})>(?=\r?$)",
                repair_range,
                new,
                flags=re.M,
            )
            if old != new:
                stream.set_data(new)
                repaired += 1
    writer.add_metadata({"/Title": title or author, "/Author": author})
    with output.open("wb") as handle:
        writer.write(handle)
    return repaired
