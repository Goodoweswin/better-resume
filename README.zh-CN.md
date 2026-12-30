# better-resume V2

[English](README.md) · [安装](#安装) · [一页成稿示例](docs/preview.png) · [文件导出](references/delivery.zh-CN.md)

**给一份原简历和岗位描述，拿到一页有重点的定制简历。** better-resume 是一个需要安装到 Codex 的中英文简历 Skill。它会挑选最能说明你适合这个岗位的经历，重排上半页，把个人贡献写具体，删去分散注意力的内容。

## 同一位候选人，换个岗位，第一条经历怎么写？

一位药学毕业生连续两年做实验室组会纪要，还参加过一次校内创业比赛。以下为虚构示例。

| 投递方向 | 招聘方先看到的内容 |
| --- | --- |
| 医药项目协调 | 连续两年按周梳理组会未决事项，逐项记录对应成员及下次汇报时间，供导师跟进研究进度。 |
| 产品助理 | 在校内创业比赛中访谈 8 名同学，梳理预约流程中的问题，据此绘制预约工具原型。 |

第一份突出持续跟进和协作，省去关联较弱的校园比赛。第二份把比赛放在项目经历首位，组会工作缩成一行。正式任职仍保留真实身份和时间，原型也不会被写成已经上线的产品。

[查看两版自我评价与选材思路](references/positioning.zh-CN.md) · [查看完整英文简历](docs/preview.png)

<details>
<summary>展开对比两份简历的手机预览</summary>

| 医药项目协调 | 产品助理 |
| --- | --- |
| [![突出两年组会跟进的简历](docs/coord.zh-CN.png)](docs/coord.zh-CN.png) | [![访谈与原型前置的简历](docs/product.zh-CN.png)](docs/product.zh-CN.png) |

</details>

## 安装

在 Codex 对话框发送下面这句话，安装一次即可。

```text
$skill-installer 请从 GitHub 的 Goodoweswin/better-resume 安装仓库根目录的 Skill，路径为 .，安装名为 better-resume。若已安装，请保留原文件。
```

新开会话，在技能列表选择 `better-resume`，发来原简历和岗位描述，再说一句就行。

> $better-resume 帮我针对这个岗位改简历。

没有完整简历，也可以给几段经历和一个求职方向。换岗位时，在同一会话里贴上新的岗位描述即可。它会重新查看原始材料，找回上一版没写、这次却有用的经历。

<details>
<summary>手动安装、更新或排查安装问题</summary>

[下载 ZIP](https://github.com/Goodoweswin/better-resume/archive/refs/heads/main.zip)，解压后找到直接包含 `SKILL.md` 的文件夹，改名为 `better-resume`，放进 Codex 的用户技能目录。内置安装器默认路径为 `~/.codex/skills/better-resume/SKILL.md`。不要多套一层文件夹。

使用 Git 的 macOS 或 Linux 用户也可以在终端首次安装。

```bash
git clone https://github.com/Goodoweswin/better-resume.git "${CODEX_HOME:-$HOME/.codex}/skills/better-resume"
```

更新前先把自己的修改备份到技能目录之外。通过 Git 安装且工作区干净时，可在克隆目录运行 `git pull --ff-only`。手动安装的用户可先将旧文件夹移出技能目录，再安装新版本。打开 `SKILL.md` 可查看 **better-resume V2** 标题。若找不到技能，请检查文件夹层级并重启 Codex。

</details>

## 使用时会怎样处理

- **直接给成稿。** 只改一句就只给一句。只有缺少会影响核心卖点的信息时，才追问一个关键问题。无需先做测评。
- **推荐一页，默认一页。** 不同岗位和不同语言各自成稿。只有明确要求时才增加页数。
- **沟通语言和简历语言可以不同。** 改已有简历时默认沿用原稿语言，也可指定翻译。用笔记新写时优先匹配岗位描述的语言，无法判断时默认英文。

可以先隐去联系方式。请把真实简历、照片和作品放在公开仓库之外。

## 文件导出

安装 Skill 后就能改文案。生成 HTML、PDF 和可编辑 Word 时再按[导出指南](references/delivery.zh-CN.md)配置工具。[中文模板](assets/resume.zh-CN.html)和[英文模板](assets/resume.html)默认 A4，也支持 US Letter。

<details>
<summary>用虚构样例检查导出环境</summary>

在安装目录使用已配好导出依赖的 Python，选择一个新输出目录。

```bash
python3 -B scripts/build.py examples/operations.html ../resume-demo --lang zh --paper letter --stem Resume --spacing 1.2
```

在 `files/` 查看成稿和校验结果，在 `review/` 检查页面预览。脚本会分别检查 PDF 和 Word 页数、正文、链接与手机布局。Word 使用 LibreOffice 渲染，实际分页可能因软件和字体而异。交付前仍需核对事实与最终版面。

</details>

[Skill 指令](SKILL.md) · [更多改写实例](references/positioning.zh-CN.md) · [写作测试](tests/writing.md)
