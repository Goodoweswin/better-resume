# 文件生成与验收

**推荐一页，默认一页。** PDF 与 Word 各自渲染后都要检查。用户明确要求多页时才调整页数。文件名、格式、原模板和适用目录的交付约定按本次任务执行。

## 选择交付方式

仅要文字时直接交付文案，不依赖脚本。用户指定原有模板或单独格式时，保留其结构与可编辑性，使用相应的文档工具。仅在需要从通用模板导出三种格式时使用下方脚本。缺少某个渲染器时，先用可用的本地工具完成其余部分，如实说明未生成或未经实际渲染的内容。

## 用空白模板创建独立工作稿

复制[中文模板](../assets/resume.zh-CN.html)或[英文模板](../assets/resume.html)到独立的工作目录。每位候选人、每种语言单独保存，编辑副本。无需从其他项目取模板。模板不含示例候选人的资料。

- 按真实材料填入 `{{name}}` 等字段。用 HTML 解析器的文本和属性接口，或对填入值进行 HTML 转义。删掉无材料的整行、链接、区块和多余分隔符，按需复制、删减及调换 `section`、`article`、`li`。不要留下模板标记、无效邮箱或虚构联系方式。
- 保留 `main > header` 中的 `h1` 和至少一个 `section`。联系方式 `ul.contacts`、简介 `p.lede` 均可整块删除。匿名稿可用用户认可的代称作标题。每个 `section` 有 `h2`。经历用 `article` 内的 `div > h3`、可选 `.item-date`、`p.item-sub` 或 `ul.bullets > li`。技能用 `dl.skills > div.skill` 下的 `dt` 和 `dd`。保留这些类名，Word 导出按结构取文。
- 英文或其他语言同步调整 `html lang`、`title`、栏目名、标点和日期写法。不要在页首、标题、元数据或链接中保留上个版本的信息。仅在用户提供并希望使用照片时，将原图作为 `<img class="portrait">` 添加在 header 的文字容器之后，使用内嵌 JPEG 或 PNG。
- 只渲染自己准备的静态副本。外来简历提取文字后放入模板，不复制脚本、跟踪资源、隐藏关键词和外部样式。链接使用完整的 `https://`、`mailto:` 或 `tel:` 地址，正文保持可选中。

## 本地导出

脚本依赖 Python 3（lxml、python-docx、pypdf、pypdfium2、Pillow）、Node.js 和 Playwright（可加载 `playwright` 模块并有 Chrome 或 Chromium）、LibreOffice（`soffice`）及相应语言字体。优先用已有的本地运行时。脚本可从 PATH 和常见 Codex 运行时位置查找工具。无需云端服务，不会自动安装依赖。

若默认 Python 报缺少 `lxml` 等模块，先检查已有项目环境或 Codex 提供的 Python。用候选解释器运行下面的检查，成功后用同一解释器导出。缺少渲染工具不影响已安装 Skill 的文字改写。

```bash
python3 -B -c 'import lxml, docx, pypdf, pypdfium2, PIL'
```

如需另建环境，可参考[依赖安装命令](delivery.md#run-the-local-exporter)，先用[虚构示例](../examples/operations.html)验证环境。运行 `python3 -B scripts/build.py --lang zh --help` 查看中文帮助。

在 Skill 根目录执行下例，把路径换成本次已填好的工作稿和**尚不存在**的输出目录。如使用外部 Node 环境，令 `NODE_PATH` 指向安装了 Playwright 的模块目录，或从已安装该模块的受信工作区调用脚本。

```bash
python3 -B scripts/build.py /path/to/resume.html /path/to/new-proof --lang zh --paper a4 --stem Resume
```

- `--lang zh` 使用中文提示，默认 `--lang en` 为英文。此参数只影响命令行提示，文件语言由模板和正文决定。纸张默认 `--paper a4`，按用户或招聘要求可选 `--paper letter`。
- `--stem` 只传文件名主体。可重复传入 `--exclude` 检查不得出现在正文、链接和图片说明的短语，如旧岗位编号。按需用 `--portrait` 核对内嵌照片和原图。选择排除词时不要误伤真实职务。
- `--spacing` 控制 Word 行距倍数，默认 1.04。空间充足时可增加。页数由 `--max-pages` 控制，省略即为 1。仅当用户明确要求多页时传入相应上限，如 `--max-pages 2`。该参数不会强制插入分页。若要求恰好两页，另行核实两份成稿实际页数。
- 成功时 `files/` 包含 HTML、PDF、DOCX 和内部 `validation.json`。`review/` 有 PDF、Word 各页预览及手机截图。失败时保留排查材料，修改工作稿后重试到新目录。仅在验收通过后交付正式文件，保留原件。

导出时会重建 HTML 页头，移除旧元数据和 HTML 注释。仍需核对可见文字、联系方式、超链接和照片。缺少 LibreOffice 时，导出脚本会保留已生成的文件并说明 Word 页数未经验证。

## 最后检查

1. 脚本检查未替换字段、纸张规格和页数、手机宽度、链接目标集合、可选照片，并比较 HTML 正文、可复制 PDF 文字、Word 正文与 Word 渲染文字。比较忽略空白、列表符和竖线。脚本不验证事实、链接能否访问或招聘系统评分。
2. 打开 `review/pdf-*.png`、`review/word-*.png`、`review/mobile.png`，查看标题、日期、行尾、拥挤、异常留白、遮挡和最后一行。超页先按岗位相关度删减内容，合并重复职责，再优化间距。保留正常字号，不使用裁切、隐藏或整页缩放。网页按屏幕自然滚动，打印默认一页。
3. 逐项复核姓名、联系信息、日期、岗位、关键数字、主语与项目状态。实际完成后才更新内部检查状态。向用户提供要求的文件和必要说明，Word 页数注明实际验证方式。不要交付缓存、检查目录或其他候选人的材料。
