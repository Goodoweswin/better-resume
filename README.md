# better-resume

把“参与过什么”写成“我做了什么判断，交付了什么，解决了谁的问题”。

**better-resume** 是一个中英文简历写作 Skill。给它一份现有简历或几段经历，再附上岗位描述，它会围绕招聘方关心的任务重组选材，帮你写出能在面试中讲清楚的个人贡献。适合校招、跨行业转岗，也适合把技术和研究经历讲给非专业读者。

**推荐一页，默认一页。** 支持单段改写、完整简历，以及 HTML、PDF 和可编辑 Word 导出。

## 同一段经历，怎么写出不同的价值

下面是一个虚构案例。候选人每周整理退货工单，发现顾客常把“已寄回”当成“退款完成”，于是画了流程图、写了四条答复。主管把这些内容收进了交班手册。

| 应聘方向 | 简历里的写法 |
| --- | --- |
| 产品运营 | 从退货工单中识别出用户容易混淆的两个节点，绘制状态图，明确寄回商品与退款完成时应分别给出什么提示。 |
| 客服培训 | 把退货流程整理成一张图和四条常见问题答复，供客服解释寄回与退款的区别，内容被主管纳入交班手册。 |

两版都保留了候选人的真实分工。没有客诉统计，就用手册采纳这个可核实的结果。更多例子见[选材与改写实例](references/positioning.md)。

## 安装

在 macOS 或 Linux 上，用 Git 将仓库克隆到 Codex 的个人技能目录。

```bash
git clone https://github.com/Goodoweswin/better-resume.git "${CODEX_HOME:-$HOME/.codex}/skills/better-resume"
```

也可以[下载 ZIP](https://github.com/Goodoweswin/better-resume/archive/refs/heads/main.zip)，解压后将文件夹改名为 `better-resume`，放进 Codex 的 `skills` 目录。确认 `better-resume/SKILL.md` 直接位于该文件夹内。开启新会话，用 `$better-resume` 调用。

## 试一试

**根据岗位定制**

> $better-resume 请根据这份 JD 和我的简历做一页中文版。把最匹配的经历放在上半页，保留个人分工，导出 HTML、PDF 和可编辑 Word。

**跨行业转岗**

> $better-resume 我从酒店前台转软件实施，参与过一次预订系统切换。请帮我找到可迁移的经验，只改项目经历，分别给出偏业务流程和偏用户培训的写法。

**英文简历**

> $better-resume Rewrite my research experience for a data analyst role. Keep it to one page, explain what I personally delivered, and flag any claims that need evidence.

没有现成简历也可以开始。写明应用场景、你亲自做过的事和最终交付物即可。联系方式可以先打码，请勿把真实简历、照片或私人材料提交到公开仓库。

## 文件导出

只改文字不需要安装导出依赖。三格式导出使用[空白 HTML 模板](assets/resume.html)，需要 Python 3、Node.js、Playwright、Chrome 或 Chromium、LibreOffice 及对应语言的字体。Python 依赖为 `lxml`、`python-docx`、`pypdf`、`pypdfium2` 和 `Pillow`。

脚本会分别渲染 PDF 和 Word，检查 A4 页数、正文一致性、链接和手机布局，并生成预览。默认任一版本超过一页就提示精简。只有明确要求多页时才调整上限。最终请核对版面、日期、数字和成果归属。

[查看导出与验收步骤](references/delivery.md) · [查看 Skill 指令](SKILL.md)
