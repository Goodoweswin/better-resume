# Export and review

**Recommend one page and default to one page.** Check both PDF and Word after rendering. Increase the limit only when the user has requested a longer resume.

## Choose the output

Writing and editing text need no export tools. Preserve an existing template or a requested format using an appropriate document editor. For matching HTML, PDF and editable Word from the supplied layout, use the steps below. If a renderer is missing, deliver the available formats and state exactly which files or checks are missing.

## Prepare a private working copy

Copy the [English template](../assets/resume.html) or [Chinese template](../assets/resume.zh-CN.html) outside the repository. Give each candidate and language a separate working folder.

- Replace fields such as `{{name}}` using HTML-safe text and attributes. Remove unsupported fields, empty list items and unused sections. Duplicate or reorder entries as needed. Never use a fake address to fill a missing field.
- Keep `main > header` with an `h1` and at least one `section` with an `h2`. The contact list `ul.contacts` and summary `p.lede` are optional. For a redacted version use an approved label.
- The Word writer expects `article` with `div > h3`, optional `.item-date`, and `p.item-sub` or `ul.bullets > li`. Keep skill labels and details in `dl.skills > div.skill` as `dt` and `dd`. Check all separators after removing a field.
- Match the document language in `html lang`, page title, headings, punctuation and dates. Remove old metadata. Only embed a photo when requested and supplied. Place `img.portrait` after the text container inside the header and use a JPEG or PNG data URI.
- Work with a clean static copy. Do not carry over scripts, tracking images, hidden text or remote styles. Use complete `https://`, `mailto:` or `tel:` links.

## Run the local exporter

Use Python 3 with `lxml`, `python-docx`, `pypdf`, `pypdfium2` and `Pillow`. The other requirements are Node.js with the `playwright` module, Google Chrome or Playwright Chromium, LibreOffice with `soffice`, and fonts covering the document's characters. Use your existing runtime if it has these dependencies.

Before asking the user to install anything, check whether the current Codex Python environment already provides the exporter modules. If the default interpreter reports a missing module such as `lxml`, run this check with the available project or Codex interpreter. Use the working interpreter for the export command below.

```bash
python3 -B -c 'import lxml, docx, pypdf, pypdfium2, PIL'
```

If you need a separate environment, install the dependencies from the repository root. For example, on macOS or Linux with Python 3, Node.js, npm and LibreOffice installed, use the following commands.

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
npm install --no-save --package-lock=false playwright
npx playwright install chromium
```

You can skip the last command if Chrome is already installed. Run the [fictional example](../examples/operations.html) first to check the environment. Use `python3 -B scripts/build.py --help` for the English options or add `--lang zh` for Chinese.

Run from the skill root with a filled-in HTML copy and a **new** output directory. If needed, set `NODE_PATH` to the module directory containing Playwright or run from a trusted workspace with Playwright installed using the full script path.

```bash
python3 -B scripts/build.py /path/to/resume.html /path/to/new-proof --lang en --paper a4 --stem Resume
```

| Option | Use |
| --- | --- |
| `--lang en` or `--lang zh` | Choose the language of help and status messages. The template and content determine the resume language. |
| `--paper a4` or `--paper letter` | Choose the paper size for all three formats. A4 is the default. |
| `--max-pages` | Defaults to 1. Change only for an explicit user request. A limit of 2 allows up to two pages. |
| `--stem` | Set the PDF and DOCX filename without directories or extensions. |
| `--exclude` | Repeat for obsolete terms to check in text, image descriptions and links. Avoid terms that are also real job titles. |
| `--portrait` | Compare the embedded photo with the supplied original. |
| `--spacing` | Set the Word line spacing multiplier. Default 1.04. |

The exporter rebuilds the HTML head and removes previous metadata and HTML comments. This is a limited check. Verify contact links, visible text and any supplied image separately. Keep generated folders private. If LibreOffice is missing, the script reports incomplete verification and preserves available files.

## Review before sharing

1. On success `files/` contains HTML, PDF, DOCX and an internal `validation.json`. The exporter checks placeholders, page size, page count, viewport widths, link targets and optional photo presence. It compares text across HTML, the PDF, the native Word document and the LibreOffice rendering, ignoring whitespace, bullet markers and vertical bars. This does not verify factual claims, live URLs or compatibility with a particular recruiting system.
2. Inspect `review/pdf-*.png`, `review/word-*.png` and `review/mobile.png`. Check names, dates, line endings, missing glyphs and the final line. For overflow, remove repetitive duties and low-value details before tuning spacing. Never clip the page. Run again in a fresh directory after edits.
3. Compare roles, numbers and project status with the candidate's sources and across translations. Mark reviews complete only after doing them. Deliver the requested files. Keep the review material, cache and other candidates' data private.
