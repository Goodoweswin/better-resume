"""Build a fresh local proof. Never change the source or an existing output."""

import argparse
import base64
import difflib
import json
import os
from pathlib import Path
import re
import shutil
import unicodedata
import subprocess
import sys
from xml.sax.saxutils import escape
from zipfile import ZipFile

from lxml import html, etree
import pypdfium2
from pypdf import PdfReader
from pdf_text import write_pdf
from word_layout import build_word

RUNTIME = Path.home() / ".cache/codex-runtimes/codex-primary-runtime/dependencies"


def compact(value):
    return re.sub(r"[\s•|\uf0b7\u00ad]+", "", unicodedata.normalize("NFC", value))


def same_text(label, actual, source):
    a, b = compact(source), compact(actual)
    if a == b:
        return
    delta = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    changes = [
        (a[max(0, i - 4) : j + 4][:55], b[max(0, k - 4) : l + 4][:55])
        for op, i, j, k, l in delta.get_opcodes()
        if op != "equal"
    ]
    raise ValueError(f"{label} 与 HTML 存在文字差异（原文、导出）{changes[:4]}")


def read_source(args):
    raw = args.html.read_text(encoding="utf-8")
    if re.search(r"\{\{[a-zA-Z_][a-zA-Z_0-9]*\}\}", raw):
        raise ValueError("仍有未替换的模板字段。没有资料的字段请连同标签删除")
    root = html.fromstring(raw)
    if len(root.xpath("//main")) != 1:
        raise ValueError("请使用单一 main 的独立简历模板")
    main = root.xpath("//main")[0]
    if root.xpath(
        '//script[not(@type="application/ld+json")] | //iframe | //object | //embed | //link[@rel="stylesheet"]'
    ):
        raise ValueError("请使用自包含静态 HTML，移除外部资源或可执行脚本")
    fields = main.xpath("./header//h1")
    if len(fields) != 1 or not fields[0].text_content().strip() or not main.findall("section"):
        raise ValueError("请使用模板中的 header、h1 和至少一个 section")
    name = fields[0].text_content().strip()
    title = (root.findtext("head/title") or "").strip() or name
    if main.xpath(
        './/section[not(.//h2)] | .//article[not(./div/h3)] | .//div[@class="skill"][not(dt and dd)]'
    ):
        raise ValueError("缺少栏目标题、经历标题或技能内容，请核对模板结构")
    for link in main.xpath(".//a"):
        if not link.text_content().strip() or not re.match(
            r"^(https?://|mailto:|tel:).+", link.get("href", ""), re.I
        ):
            raise ValueError("请补全链接文字和完整地址，或删除空链接")
    text = main.text_content()
    for term in args.exclude:
        if compact(term) and compact(term).casefold() in compact(text).casefold():
            raise ValueError("正文仍含排除词 " + term)
    portraits = main.xpath('./header//img[@class="portrait"]/@src')
    if len(portraits) > 1 or len(portraits) != len(root.xpath("//img")):
        raise ValueError("模板只支持一张可选的页首照片")
    photo = None
    if portraits:
        if not portraits[0].startswith("data:image/") or ";base64," not in portraits[0]:
            raise ValueError("照片应内嵌在 HTML 中")
        photo = base64.b64decode(portraits[0].split(",", 1)[1], validate=True)
    if args.portrait and args.portrait.read_bytes() != photo:
        raise ValueError("HTML 照片与指定原图不一致")
    return raw, main, name, photo, title


def run_renderer(source, docx, review):
    env = dict(os.environ)
    node = RUNTIME / "node/bin/node"
    if node.exists():
        env["NODE_PATH"] = os.pathsep.join(
            filter(None, [env.get("NODE_PATH"), str(RUNTIME / "node/node_modules")])
        )
    renderer = Path(__file__).with_name("print.cjs")
    subprocess.run(
        [node if node.exists() else "node", renderer, source, review],
        env=env,
        check=True,
        timeout=90,
    )
    office = RUNTIME / "bin/override/soffice"
    word_dir = review / "word"
    word_dir.mkdir()
    if sys.platform == "darwin" and office.exists():
        font_dirs = [
            Path("/System/Library/Fonts"),
            Path("/System/Library/Fonts/Supplemental"),
            RUNTIME
            / "native/libreoffice-headless/libreoffice/LibreOfficeDev.app/Contents/Resources/fonts/truetype",
        ]
        config = review / "fontconfig.xml"
        dirs = "".join(f"<dir>{escape(str(d))}</dir>" for d in font_dirs if d.exists())
        config.write_text(
            f"<fontconfig>{dirs}<cachedir>{escape(str(review/'cache'))}</cachedir></fontconfig>"
        )
        env["FONTCONFIG_FILE"] = str(config)
    if not office.exists():
        office = shutil.which("soffice") or shutil.which("libreoffice")
        if not office:
            office = next(
                (
                    f
                    for f in (
                        Path("/Applications/LibreOffice.app/Contents/MacOS/soffice"),
                        Path(os.environ.get("ProgramFiles", "C:/Program Files"))
                        / "LibreOffice/program/soffice.exe",
                    )
                    if f.is_file()
                ),
                None,
            )
        if not office:
            raise FileNotFoundError("需要 LibreOffice 核对 Word 的实际页数，请检查 soffice 路径")
    subprocess.run(
        [
            office,
            "-env:UserInstallation=" + (review / "profile").as_uri(),
            "--headless",
            "--convert-to",
            "pdf",
            "--outdir",
            word_dir,
            docx,
        ],
        env=env,
        check=True,
        timeout=90,
    )
    return word_dir / (docx.stem + ".pdf")


def check_docx(docx, expected, links, photo):
    with ZipFile(docx) as archive:
        document = etree.fromstring(archive.read("word/document.xml"))
        ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
        same_text("Word", "".join(document.xpath("//w:t/text()", namespaces=ns)), expected)
        rels = etree.fromstring(archive.read("word/_rels/document.xml.rels"))
        if {r.get("Target") for r in rels if r.get("Type", "").endswith("/hyperlink")} != links:
            raise ValueError("Word 链接与 HTML 不一致")
        if photo and not any(
            archive.read(f) == photo for f in archive.namelist() if f.startswith("word/media/")
        ):
            raise ValueError("Word 未包含原照片")


def inspect_pdf(path, preview, expected, limit, links=None, has_photo=False):
    reader = PdfReader(path)
    prefix = "pdf" if links is not None else "word"
    with pypdfium2.PdfDocument(path) as doc:
        for index, page in enumerate(doc):
            page.render(scale=1.65).to_pil().save(preview / f"{prefix}-{index+1}.png")
    pages = reader.pages
    if not 1 <= len(pages) <= limit:
        raise ValueError(f"{prefix} 渲染为 {len(pages)} 页，页数上限为 {limit}，请调整内容后重试")
    for page in pages:
        size = [float(page.mediabox.width), float(page.mediabox.height)]
        if any(abs(v - ref) > 2 for v, ref in zip(size, (595.28, 841.89))):
            raise ValueError(f"{path} 不是纵向 A4，尺寸 {size}")
    same_text(path.name, "".join(p.extract_text() for p in pages), expected)
    if links is not None:
        actions = [a.get_object().get("/A", {}) for p in pages for a in p.get("/Annots", [])]
        if {str(a["/URI"]) for a in actions if "/URI" in a} != links:
            raise ValueError("PDF 链接与 HTML 不一致")
    if has_photo and not list(pages[0].images.keys()):
        raise ValueError(f"{path} 缺少照片")
    return len(pages)


def build(args):
    if args.max_pages < 1 or not 0 < args.spacing < float("inf"):
        raise ValueError("页数上限和行距必须为正数")
    raw, main, name, photo, title = read_source(args)
    stem = args.stem or (name + "_resume")
    if (
        Path(stem).name != stem
        or stem in ("", ".", "..")
        or re.search(r'[<>:"/\\|?*\x00-\x1f]', stem)
    ):
        raise ValueError("--stem 应为无目录的文件名")
    root = args.output.resolve()
    root.mkdir(parents=True, exist_ok=False)
    files, review = root / "files", root / "review"
    files.mkdir()
    review.mkdir()
    source, docx, pdf = files / "resume.html", files / (stem + ".docx"), files / (stem + ".pdf")
    source.write_text(raw, encoding="utf-8")
    text, links = main.text_content(), set(main.xpath(".//a/@href"))
    build_word(main, photo, docx, args.spacing)
    check_docx(docx, text, links, photo)
    rendered = run_renderer(source, docx, review)
    repairs = write_pdf(review / "browser-print.pdf", pdf, name, title)
    pdf_count = inspect_pdf(pdf, review, text, args.max_pages, links, bool(photo))
    word_count = inspect_pdf(rendered, review, text, args.max_pages, has_photo=bool(photo))
    report = dict(
        pdf_pages=pdf_count,
        word_render_pages=word_count,
        paper="A4",
        selectable_text_matches_html=True,
        docx_text_matches_html=True,
        rendered_docx_text_matches_html=True,
        links_match_all_formats=True,
        cjk_font_maps_repaired=repairs,
        max_pages=args.max_pages,
        portrait_present=bool(photo),
        portrait_compared_to_file=bool(args.portrait),
        screen_widths=json.loads((review / "widths.json").read_text()),
        visual_review="pending",
        factual_review="pending",
    )
    (files / "validation.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    print(
        f"三格式自动检查通过。人工核对正文事实与 {review} 中的 pdf-*.png、word-*.png 和 mobile.png 后再交付。"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("html", type=Path, help="已填好内容的 resume.html 工作稿")
    parser.add_argument("output", type=Path, help="尚不存在的临时输出目录")
    parser.add_argument("--stem", help="PDF、Word 的共用文件名，不含扩展名")
    parser.add_argument(
        "--exclude", action="append", default=[], help="本次不得出现在正文的短语，按需重复传入"
    )
    parser.add_argument(
        "--max-pages", type=int, default=1, help="PDF 和 Word 各自的页数上限，推荐并默认 1 页"
    )
    parser.add_argument("--portrait", type=Path, help="校验内嵌证件照与原图相同")
    parser.add_argument("--spacing", type=float, default=1.04, help="Word 行距倍数")
    try:
        build(parser.parse_args())
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        sys.exit(f"未通过检查，保留已有文件供排查。{error}")
