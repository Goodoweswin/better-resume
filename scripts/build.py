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
from urllib.parse import unquote

RUNTIME = Path.home() / ".cache/codex-runtimes/codex-primary-runtime/dependencies"
PAPER = {"a4": ("A4", (210, 297)), "letter": ("Letter", (215.9, 279.4))}
LANG = "en"


def msg(en, zh):
    return zh if LANG == "zh" else en


def apply_paper(raw, paper, width_mm):
    """Only change styles in the exported copy, leaving the input and its language alone."""

    def update_style(match):
        style = re.sub(
            r"(@page\s*\{[^{}]*?\bsize\s*:\s*)[^;}]+", lambda m: m[1] + paper, match[0], flags=re.I
        )
        return re.sub(
            r"(width\s*:\s*min\(\s*100%\s*,\s*)(?:210mm|215\.9mm|8\.5in)(\s*\))",
            lambda m: f"{m[1]}{width_mm}mm{m[2]}",
            style,
            flags=re.I,
        )

    raw = re.sub(r"<style\b[^>]*>.*?</style\s*>", update_style, raw, flags=re.I | re.S)
    if not re.search(r"@page\s*\{[^{}]*?\bsize\s*:", raw, re.I):
        style = f"<style>@page {{ size: {paper}; margin: 14mm 16mm; }}</style>"
        if re.search(r"</head\s*>", raw, re.I):
            raw = re.sub(r"</head\s*>", style + "</head>", raw, count=1, flags=re.I)
        else:
            raw = re.sub(r"<main\b", style + "<main", raw, count=1, flags=re.I)
    return raw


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
    raise ValueError(
        msg(
            f"Text in {label} differs from HTML (source, export) {changes[:4]}",
            f"{label} 与 HTML 存在文字差异（原文、导出）{changes[:4]}",
        )
    )


def read_source(args):
    from lxml import html, etree

    raw = args.html.read_text(encoding="utf-8")
    if re.search(r"\{\{[a-zA-Z_][a-zA-Z_0-9]*\}\}", raw):
        raise ValueError(
            msg(
                "Fill in all template fields or remove unused elements.",
                "仍有未替换的模板字段。没有资料的字段请连同标签删除",
            )
        )
    try:
        root = html.document_fromstring(raw, parser=html.HTMLParser(remove_comments=True))
    except etree.ParserError as exc:
        raise ValueError(
            msg(
                "Check the source HTML. It could not be parsed.",
                "无法读取源 HTML，请核对文件内容。",
            )
        ) from exc
    if len(root.xpath("//main")) != 1:
        raise ValueError(
            msg(
                "Use a standalone HTML document with one main element.",
                "请使用单一 main 的独立简历模板",
            )
        )
    main = root.xpath("//main")[0]
    if root.xpath(
        '//script[not(@type="application/ld+json")] | //iframe | //object | //embed | //link[@rel="stylesheet"]'
    ):
        raise ValueError(
            msg(
                "Remove external resources and executable scripts from the HTML.",
                "请使用自包含静态 HTML，移除外部资源或可执行脚本",
            )
        )
    # Rebuild the head rather than inheriting author, title, tracking or JSON-LD from old drafts.
    title = "个人简历" if root.get("lang", "").lower().startswith("zh") else "Resume"
    clean = html.document_fromstring(
        '<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title></title></head><body></body></html>'
    )
    clean.set("lang", root.get("lang", "en"))
    clean.find("head/title").text = title
    for css in root.xpath("/html/head/style"):
        etree.SubElement(clean.find("head"), "style").text = css.text
    for entry in main.xpath(".//script | .//meta | .//link | .//template | .//*[@hidden]"):
        entry.drop_tree()
    fields = main.xpath("./header//h1")
    if len(fields) != 1 or not fields[0].text_content().strip() or not main.findall("section"):
        raise ValueError(
            msg(
                "Keep the template header, one nonempty h1 and at least one section.",
                "请使用模板中的 header、h1 和至少一个 section",
            )
        )
    name = fields[0].text_content().strip()
    for node in main.iter():
        for key in list(node.attrib):
            if key not in {
                "class",
                "id",
                "lang",
                "dir",
                "href",
                "src",
                "alt",
                "style",
                "role",
                "aria-labelledby",
            }:
                del node.attrib[key]
    main.tail = None
    clean.find("body").append(main)
    raw = html.tostring(clean, encoding="unicode", method="html", doctype="<!doctype html>")
    if main.xpath(
        './/section[not(.//h2)] | .//article[not(./div/h3)] | .//div[@class="skill"][not(dt and dd)]'
    ):
        raise ValueError(
            msg(
                "Check for missing section headings, experience titles or skill details.",
                "缺少栏目标题、经历标题或技能内容，请核对模板结构",
            )
        )
    for link in main.xpath(".//a"):
        if not link.text_content().strip() or not re.match(
            r"^(https?://|mailto:|tel:).+", link.get("href", ""), re.I
        ):
            raise ValueError(
                msg(
                    "Provide link text and a complete URL, or remove the empty link.",
                    "请补全链接文字和完整地址，或删除空链接",
                )
            )
    fields_to_check = [main.text_content(), *main.xpath(".//img/@alt")]
    for url in main.xpath(".//a/@href"):
        fields_to_check.extend((url, unquote(url)))
    for term in args.exclude:
        if compact(term) and any(
            compact(term).casefold() in compact(v).casefold() for v in fields_to_check
        ):
            raise ValueError(
                msg("The document contains an excluded phrase — ", "正文仍含排除词 ") + term
            )
    portraits = main.xpath('./header//img[@class="portrait"]/@src')
    if len(portraits) > 1 or len(portraits) != len(main.xpath(".//img")):
        raise ValueError(
            msg(
                "The only supported image is one optional portrait in the header.",
                "模板只支持一张可选的页首照片",
            )
        )
    photo = None
    if portraits:
        if not re.match(r"^data:image/(?:jpeg|png);base64,", portraits[0], re.I):
            raise ValueError(
                msg("Embed the portrait as a base64 image in the HTML.", "照片应内嵌在 HTML 中")
            )
        try:
            photo = base64.b64decode(portraits[0].split(",", 1)[1], validate=True)
        except ValueError as exc:
            raise ValueError(
                msg("Invalid base64 portrait.", "内嵌照片的 base64 编码无效。")
            ) from exc
    if args.portrait and args.portrait.read_bytes() != photo:
        raise ValueError(
            msg(
                "The HTML portrait differs from the supplied original.", "HTML 照片与指定原图不一致"
            )
        )
    return raw, main, name, photo, title


def print_html(source, review, paper):
    env = dict(os.environ)
    node = RUNTIME / "node/bin/node"
    if node.exists():
        env["NODE_PATH"] = os.pathsep.join(
            filter(None, [env.get("NODE_PATH"), str(RUNTIME / "node/node_modules")])
        )
    renderer = Path(__file__).with_name("print.cjs")
    subprocess.run(
        [node if node.exists() else "node", renderer, source, review, paper, LANG],
        env=env,
        check=True,
        timeout=90,
    )
    return set(json.loads((review / "browser-links.json").read_text(encoding="utf-8")))


def render_word(docx, review):
    env = dict(os.environ)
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
            raise FileNotFoundError(
                msg(
                    "LibreOffice is required to check the rendered Word page count. Check the path to soffice.",
                    "需要 LibreOffice 核对 Word 的实际页数，请检查 soffice 路径",
                )
            )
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
    result = word_dir / (docx.stem + ".pdf")
    if not result.is_file():
        raise ValueError(
            msg("LibreOffice did not render the Word document.", "LibreOffice 未能渲染 Word 文件。")
        )
    return result


def check_docx(docx, expected, links, photo):
    from lxml import etree

    with ZipFile(docx) as archive:
        document = etree.fromstring(archive.read("word/document.xml"))
        ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
        same_text("Word", "".join(document.xpath("//w:t/text()", namespaces=ns)), expected)
        rels = etree.fromstring(archive.read("word/_rels/document.xml.rels"))
        if {r.get("Target") for r in rels if r.get("Type", "").endswith("/hyperlink")} != links:
            raise ValueError(msg("Word links differ from HTML links.", "Word 链接与 HTML 不一致"))
        if photo and not any(
            archive.read(f) == photo for f in archive.namelist() if f.startswith("word/media/")
        ):
            raise ValueError(
                msg("The original portrait is missing from Word.", "Word 未包含原照片")
            )


def inspect_pdf(path, preview, expected, limit, paper, links=None, has_photo=False):
    import pypdfium2
    from pypdf import PdfReader

    paper_name, size_mm = PAPER[paper]
    size_pt = tuple(mm * 72 / 25.4 for mm in size_mm)
    reader = PdfReader(path)
    prefix = "pdf" if links is not None else "word"
    with pypdfium2.PdfDocument(path) as doc:
        for index, page in enumerate(doc):
            page.render(scale=1.65).to_pil().save(preview / f"{prefix}-{index+1}.png")
    pages = reader.pages
    if not 1 <= len(pages) <= limit:
        raise ValueError(
            msg(
                f"{prefix.upper()} rendered {len(pages)} pages (limit {limit}). Shorten the content and retry.",
                f"{prefix} 渲染为 {len(pages)} 页，页数上限为 {limit}，请调整内容后重试",
            )
        )
    for page in pages:
        size = [float(page.mediabox.width), float(page.mediabox.height)]
        if any(abs(v - ref) > 2 for v, ref in zip(size, size_pt)):
            raise ValueError(
                msg(
                    f"Expected portrait {paper_name} in {path}. Found {size} pt.",
                    f"{path} 不是纵向 {paper_name}，尺寸 {size} pt。",
                )
            )
    same_text(path.name, "".join(p.extract_text() for p in pages), expected)
    if links is not None:
        actions = [a.get_object().get("/A", {}) for p in pages for a in p.get("/Annots", [])]
        if {str(a["/URI"]) for a in actions if "/URI" in a} != links:
            raise ValueError(msg("PDF links differ from HTML links.", "PDF 链接与 HTML 不一致"))
    if has_photo and not list(pages[0].images.keys()):
        raise ValueError(msg(f"Missing portrait in {path}.", f"{path} 缺少照片"))
    return len(pages)


def build(args):
    if args.max_pages < 1 or not 0 < args.spacing < float("inf"):
        raise ValueError(
            msg("The page limit and line spacing must be positive.", "页数上限和行距必须为正数")
        )
    raw, main, name, photo, title = read_source(args)
    from pdf_text import write_pdf
    from word_layout import build_word
    from docx.image.exceptions import UnrecognizedImageError

    paper_name, size_mm = PAPER[args.paper]
    raw = apply_paper(raw, paper_name, size_mm[0])
    stem = args.stem or (name + "_resume")
    if (
        Path(stem).name != stem
        or stem in ("", ".", "..")
        or re.search(r'[<>:"/\\|?*\x00-\x1f]', stem)
    ):
        raise ValueError(
            msg("Use a filename without a directory for --stem.", "--stem 应为无目录的文件名")
        )
    root = args.output.resolve()
    try:
        root.mkdir(parents=True, exist_ok=False)
    except FileExistsError as exc:
        raise ValueError(
            msg(
                "Choose a new output directory. This path already exists.",
                "输出路径已存在，请使用新目录。",
            )
        ) from exc
    files, review = root / "files", root / "review"
    files.mkdir()
    review.mkdir()
    source, docx, pdf = files / "resume.html", files / (stem + ".docx"), files / (stem + ".pdf")
    source.write_text(raw, encoding="utf-8")
    text, links = main.text_content(), set(main.xpath(".//a/@href"))
    try:
        build_word(main, photo, docx, args.spacing, size_mm)
    except UnrecognizedImageError as exc:
        raise ValueError(
            msg("Supply a valid PNG or JPEG portrait.", "请使用有效的 PNG 或 JPEG 照片。")
        ) from exc
    check_docx(docx, text, links, photo)
    browser_links = print_html(source, review, paper_name)
    repairs = write_pdf(review / "browser-print.pdf", pdf, name, title)
    pdf_count = inspect_pdf(
        pdf, review, text, args.max_pages, args.paper, browser_links, bool(photo)
    )
    try:
        rendered = render_word(docx, review)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        raise ValueError(
            msg(
                f"HTML and PDF are available in {files}. DOCX content matched, but Word pagination is unverified. {error}",
                f"HTML 和 PDF 已生成于 {files}。DOCX 正文已核对，Word 分页未验证。{error}",
            )
        ) from error
    word_count = inspect_pdf(
        rendered, review, text, args.max_pages, args.paper, has_photo=bool(photo)
    )
    report = dict(
        document_language=main.getroottree().getroot().get("lang"),
        pdf_pages=pdf_count,
        word_render_pages=word_count,
        paper=paper_name,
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
        msg(
            f"All three formats passed the automated checks. Verify the facts and inspect pdf-*.png, word-*.png and mobile.png in {review} before delivery.",
            f"三格式自动检查通过。人工核对正文事实与 {review} 中的 pdf-*.png、word-*.png 和 mobile.png 后再交付。",
        )
    )


class CommandParser(argparse.ArgumentParser):
    def format_help(self):
        help_text = super().format_help()
        if LANG == "zh":
            return (
                help_text.replace("usage: ", "用法  ", 1)
                .replace("positional arguments:", "位置参数")
                .replace("optional arguments:", "选项")
                .replace("options:", "选项")
            )
        return help_text

    def error(self, message):
        if LANG == "zh":
            self.exit(2, "命令参数错误，请运行 --lang zh --help 查看用法。\n" + message + "\n")
        super().error(message)


def parse_options():
    global LANG
    # Parse the interface language before rendering help. Document language comes from HTML.
    probe = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    probe.add_argument("--lang", default="en")
    LANG = probe.parse_known_args()[0].lang
    parser = CommandParser(
        add_help=False,
        allow_abbrev=False,
        description=msg(
            "Export a resume to HTML, PDF and editable Word. A new output folder is required.",
            "将简历导出为 HTML、PDF 和可编辑 Word。使用新的输出目录，保留原稿。",
        ),
    )
    parser.add_argument(
        "-h", "--help", action="help", help=msg("Show this help and exit.", "显示帮助并退出。")
    )
    parser.add_argument(
        "html", type=Path, help=msg("Completed HTML resume.", "已填好内容的 HTML 简历。")
    )
    parser.add_argument(
        "output", type=Path, help=msg("New output directory.", "尚不存在的输出目录。")
    )
    parser.add_argument(
        "--lang",
        choices=("en", "zh"),
        default="en",
        help=msg(
            "Interface language only (default en).", "命令行界面语言，默认 en，不改变简历语言。"
        ),
    )
    parser.add_argument(
        "--paper",
        choices=tuple(PAPER),
        default="a4",
        help=msg("Paper size for all formats (default a4).", "三种格式的纸张尺寸，默认 a4。"),
    )
    parser.add_argument(
        "--stem",
        help=msg(
            "Filename without extension for PDF and Word.", "PDF 与 Word 共用的文件名，不含扩展名。"
        ),
    )
    parser.add_argument(
        "--exclude",
        action="append",
        default=[],
        help=msg(
            "Check text, links and image descriptions. Repeat as needed.",
            "检查正文、链接和图片说明中的排除词，可重复传入。",
        ),
    )
    parser.add_argument(
        "--max-pages",
        type=int,
        default=1,
        help=msg(
            "Page limit for both PDF and Word (recommended and default 1).",
            "PDF 和 Word 各自的页数上限，推荐并默认 1 页。",
        ),
    )
    parser.add_argument(
        "--portrait",
        type=Path,
        help=msg("Compare the embedded portrait with this file.", "校验内嵌证件照与原图相同。"),
    )
    parser.add_argument(
        "--spacing",
        type=float,
        default=1.04,
        help=msg("Word line spacing multiplier (default 1.04).", "Word 行距倍数，默认 1.04。"),
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_options()
    try:
        build(args)
    except ImportError as error:
        sys.exit(
            msg(
                f"Missing export dependency. Check your Python environment. {error}",
                f"缺少导出依赖，请检查 Python 环境。{error}",
            )
        )
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        sys.exit(msg(f"Export failed. {error}", f"导出未通过。{error}"))
