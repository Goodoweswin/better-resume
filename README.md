![better-resume · A Codex skill · One page that shows what you did](docs/cover.svg)

<p align="center">
  <a href="#install">Install</a> &nbsp; · &nbsp;
  <a href="README.zh-CN.md">简体中文</a> &nbsp; · &nbsp;
  <a href="docs/preview.png">Sample resume</a> &nbsp; · &nbsp;
  <a href="references/delivery.md">Export guide</a>
</p>

**better-resume V2** is a Codex skill that turns your resume and a job description into a focused, one-page application. It chooses what to lead with, what to shorten and what to leave out. Write in English or Chinese.

## Same person, two openings

A pharmacy graduate took weekly lab meeting notes for two years and entered a campus entrepreneurship competition. Which experience should get the first few lines?

| Applying for | What the recruiter sees first |
| --- | --- |
| Pharmaceutical project coordinator | Kept a weekly log of unresolved questions, team contacts and reporting dates for two years. The supervisor used it to review progress. |
| Product assistant | Interviewed eight students about booking problems and turned their feedback into a prototype for a campus entrepreneurship competition. |

The first version puts research experience near the top and leaves out the optional competition. The second opens with the prototype and trims the meeting notes to one line. The candidate never shipped the tool. Both drafts keep the facts straight.

[See how the two drafts differ](references/positioning.md) · [View a complete one-page example](docs/preview.png)

<details>
<summary>Compare the two mobile previews</summary>

| Project coordination | Product |
| --- | --- |
| [![Resume emphasizing two years of weekly follow-up](docs/coord.en.png)](docs/coord.en.png) | [![Resume leading with interviews and a prototype](docs/product.en.png)](docs/product.en.png) |

</details>

## Install

Install once in Codex. Send this message in a Codex chat.

```text
$skill-installer Install the skill from the root of Goodoweswin/better-resume on GitHub. Use path . and name better-resume. Keep any existing installation intact.
```

Start a new chat, select `better-resume` from the skills list, attach your resume and paste the job description. A few notes and a target role also work.

> $better-resume Tailor my resume to this job.

You can switch openings in the same chat. The skill revisits your original material, including relevant details the last draft left out. If a missing fact would change the main point, it can ask one focused question. You can also request just a single bullet.

<details>
<summary>ZIP installation, Git and updates</summary>

[Download the ZIP](https://github.com/Goodoweswin/better-resume/archive/refs/heads/main.zip). Extract it, find the directory directly containing `SKILL.md`, rename that directory `better-resume` and place it inside the Codex user skills directory. For the bundled installer the default is `~/.codex/skills/better-resume/SKILL.md`. Avoid nesting the folder twice.

For a fresh installation on macOS or Linux with Git, run the following in a terminal.

```bash
git clone https://github.com/Goodoweswin/better-resume.git "${CODEX_HOME:-$HOME/.codex}/skills/better-resume"
```

For an update, back up your edits outside the skills directory first. With a clean Git clone, run `git pull --ff-only` inside that clone. For a manual install, move the existing folder outside the skills directory before installing the new copy. Check for **better-resume V2** in `SKILL.md`. If the skill is missing, check the folder level and restart Codex.

</details>

## What you get

- **One page is recommended and is the default**, including for senior roles. Request more pages explicitly. Each job or language gets its own version.
- **A resume grounded in your experience.** It highlights your decisions and concrete contributions. Formal jobs, dates and titles stay accurate. A sample, a job ad or a team outcome cannot supply missing personal achievements.
- **Your choice of language.** Keep the original language or request a translation. A new draft follows the posting when clear and otherwise defaults to English. You can ask for feedback in a different language.

Redact contact details if you like. Keep real resumes, photos and generated files outside this public repository. All examples are fictional.

## File export

Writing in Codex works after installation. To produce HTML, PDF and editable Word, see the [local export setup](references/delivery.md#run-the-local-exporter). The [English](assets/resume.html) and [Chinese](assets/resume.zh-CN.html) templates support A4 by default and US Letter on request.

<details>
<summary>Run the sample export</summary>

From the installed skill directory, use a Python environment with the export dependencies and a new output folder.

```bash
python3 -B scripts/build.py examples/operations.html ../resume-demo --paper letter --stem Resume --spacing 1.2
```

Find the resume and validation report in `files/` and the page previews in `review/`. The exporter checks the PDF and Word page counts separately, compares text and links, and tests mobile layout. Word pagination uses LibreOffice and can vary with the application and fonts. Review the final layout and claims yourself.

</details>

[Skill instructions](SKILL.md) · [Writing examples](references/positioning.md) · [Writing checks](tests/writing.md)
