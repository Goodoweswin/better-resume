# better-resume

[English](README.md) · 简体中文 · [一页英文成稿](docs/preview.png) · [导出指南](references/delivery.zh-CN.md)

把“参与过什么”写成“我做了什么判断，交付了什么，解决了谁的问题”。

**better-resume** 是一个中英文简历写作 Skill。给它一份现有简历或几段经历，再附上岗位描述，它会围绕招聘方关心的任务重组选材，帮你写出能在面试中讲清楚的个人贡献。适合校招、跨行业转岗，也适合把技术和研究经历讲给非专业读者。

**推荐一页，默认一页。** 支持单段改写、完整简历，以及 HTML、PDF 和可编辑 Word 导出。

## 同一段经历，怎么写出不同的价值

下面是一个虚构案例。候选人每周整理退货工单，发现顾客常把“已寄回”当成“退款完成”，于是画了流程图、写了四条答复。主管把这些内容收进了交班手册。

| 应聘方向 | 简历里的写法 |
| --- | --- |
| 产品运营 | 从退货工单中识别出用户容易混淆的两个节点，绘制状态图，明确寄回商品与退款完成时应分别给出什么提示。 |
| 客服培训 | 把退货流程整理成一张图和四条常见问题答复，供客服解释寄回与退款的区别，内容被主管纳入交班手册。 |

两版都保留了候选人的真实分工。没有客诉统计，就用手册采纳这个可核实的结果。更多例子见[选材与改写实例](references/positioning.zh-CN.md)。

## 安装

在 macOS 或 Linux 上可以直接运行以下命令。

```bash
git clone https://github.com/Goodoweswin/better-resume.git "${CODEX_HOME:-$HOME/.codex}/skills/better-resume"
```

也可以[下载 ZIP](https://github.com/Goodoweswin/better-resume/archive/refs/heads/main.zip)，解压后找到含有 `SKILL.md` 的文件夹，将它改名为 `better-resume` 并放入 `$CODEX_HOME/skills`，使用默认目录时放入 `~/.codex/skills`。确认路径为 `better-resume/SKILL.md`，避免多套一层目录。如果已有同名版本，请先保留自己的改动。开启新会话，用 `$better-resume` 调用。仅改文案不需要安装导出依赖。

## 试一试

可以用中文沟通，单独指定成稿语言。修改现有简历时默认沿用原稿语言。用零散笔记新写简历时，优先匹配岗位描述的语言，没有其他提示则默认英文。

**根据岗位定制**

> $better-resume 请根据这份 JD 和我的简历做一页中文版。把最匹配的经历放在上半页，保留个人分工，导出 HTML、PDF 和可编辑 Word。

**跨行业转岗**

> $better-resume 我从酒店前台转软件实施，参与过一次预订系统切换。请帮我找到可迁移的经验，只改项目经历，分别给出偏业务流程和偏用户培训的写法。

**英文简历**

> $better-resume 根据我的中文简历和这份英文 JD，改成一页英文简历，用中文说明取舍。保留本人分工，论文、资历和项目进展按原始材料写。

**双语投递**

> $better-resume 同一份经历分别做中文和英文简历，每种语言一页。中文用 A4，英文按招聘要求用 US Letter。核对两版的职位、时间、数字和成果归属。

没有现成简历也可以开始。写明应用场景、你亲自做过的事和最终交付物即可。联系方式可以先打码，请勿把真实简历、照片或私人材料提交到公开仓库。

## 文件导出

三格式导出可选[中文模板](assets/resume.zh-CN.html)或[英文模板](assets/resume.html)，需要 Python 3、Node.js、Playwright、Chrome 或 Chromium、LibreOffice 及对应语言的字体。Python 依赖为 `lxml`、`python-docx`、`pypdf`、`pypdfium2` 和 `Pillow`。

脚本会分别渲染 PDF 和 Word，核对纸张规格、页数、正文、链接和手机布局，并生成预览。默认纸张为 A4，可按要求改用 US Letter。任一版本超过一页就提示精简。只有明确要求多页时才调整上限。最终请核对版面、日期、数字和成果归属。

在仓库根目录运行下面的命令，即可用虚构履历试跑英文导出。提示信息为中文。输出目录须为新目录。

```bash
python3 -B scripts/build.py examples/operations.html ../resume-demo --lang zh --paper letter --stem Resume --spacing 1.2
```

[查看导出与验收步骤](references/delivery.zh-CN.md) · [查看 Skill 指令](SKILL.md)
