![better-resume · A Codex skill · One page that shows what you did](docs/cover.svg)

<p align="center">
  <a href="#install">Install</a> &nbsp; · &nbsp;
  <a href="#try-it">Try it</a> &nbsp; · &nbsp;
  <a href="docs/preview.png">Sample resume</a> &nbsp; · &nbsp;
  <a href="references/delivery.md">Export guide</a> &nbsp; · &nbsp;
  <a href="README.zh-CN.md">简体中文</a>
</p>

**better-resume** turns rough notes and a job description into a one-page resume you can explain in an interview. Use it in Codex to rewrite a bullet, highlight transferable skills or prepare separate English and Chinese applications. Export HTML, PDF and editable Word when you need files.

## What did you actually do?

<a href="docs/preview.png"><img src="docs/preview.png" alt="One-page sample resume for a hotel supervisor moving into software implementation" width="31%" align="right"></a>

**First draft**

> Helped with a booking system rollout.

**One useful follow-up**

What did you do when a booking went wrong?

**The candidate's notes**

The project manager ran the rollout. I found that changing dates sometimes created a second booking. I reproduced the error, sent the steps to the vendor, tested the fixes and told the project manager what still failed.

**For a software implementation role**

- Reproduced a duplicate booking error triggered by date changes and sent the vendor the steps to recreate it.
- Retested the vendor’s fixes and reported unresolved cases to the project manager.

The rewrite gives the interviewer something specific to ask about. No invented impact figures or inflated ownership.

[View the fictional one-page example](docs/preview.png) · [Read more rewrites](references/positioning.md)

<br clear="right">

## Install

In a terminal on macOS or Linux, clone the skill into your Codex skills folder.

```bash
git clone https://github.com/Goodoweswin/better-resume.git "${CODEX_HOME:-$HOME/.codex}/skills/better-resume"
```

Or [download the ZIP](https://github.com/Goodoweswin/better-resume/archive/refs/heads/main.zip). Extract it, find the folder containing `SKILL.md`, rename that folder `better-resume` and put it in your Codex `skills` directory. The default path is `~/.codex/skills/better-resume/SKILL.md`.

Start a new Codex session and type `$better-resume`. **Text editing needs no export tools.** You can start with redacted notes. Keep real applications, contact details and photos outside this public repository.

## Try it

**Make a career change**

> $better-resume I’m moving from hotel operations into software implementation. Use my notes and this job description to rewrite my top three bullets. Explain which details show transferable skills.

**Show technical work to a broader audience**

> $better-resume Rewrite this research project for a data analyst role. Keep one technical detail that helps a specialist judge the work. Give me a version a recruiter can understand.

**Work across languages**

> $better-resume Turn my Chinese resume into a one-page English resume for this posting. Give feedback in Chinese. Keep job titles, dates, numbers and project status consistent.

**One page is recommended and is the default**, including for senior roles. Ask explicitly for more pages if needed. New drafts use the target posting’s language when clear and otherwise default to English. Existing resumes keep their language unless you request a translation or the application specifies one.

## Export a sample

With the [export dependencies](references/delivery.md#run-the-local-exporter) available, run this from the repository root. Choose a fresh output folder for each run.

```bash
python3 -B scripts/build.py examples/operations.html ../resume-demo --paper letter --stem Resume --spacing 1.2
```

The [fictional example](examples/operations.html) works without personal data. For your own application, start with the [English](assets/resume.html) or [Chinese](assets/resume.zh-CN.html) template. A4 is the default. US Letter works with either language.

| Output | What you get |
| --- | --- |
| `files/` | HTML, PDF, editable DOCX and an internal validation report |
| `review/` | PDF and Word page previews, a mobile screenshot and temporary rendering files |

The exporter checks the PDF and Word page counts independently, compares extracted text and link targets, and checks for mobile overflow. Review the claims and final layout yourself. Word pagination is verified with LibreOffice and can vary by application and installed fonts.

[Skill instructions](SKILL.md) · [Writing examples](references/positioning.md) · [Export and review](references/delivery.md) · [Writing checks](tests/writing.md)
