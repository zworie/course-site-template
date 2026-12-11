# Course site template

The shared engine behind Dr. Ziteng Wang's open course websites, such as
[ISYE 504](https://zworie.github.io/ISYE504-F26/). Course materials are written in Markdown;
this template turns them into a static site served by GitHub Pages: a home page, a Weeks page,
Homework, Resources, and one page per document, with notebooks opening in Google Colab.

Light and dark mode, phone layout, and WCAG AA contrast are built in. The look (white, soft gray,
one royal-blue accent, Manrope type) matches [zworie/zwang](https://github.com/zworie/zwang).

## What is in here

| Path | What it is |
|---|---|
| `tools/build.py` | The engine. Course-neutral: it reads everything course-specific from `course.yml`. |
| `assets/style.css` | The stylesheet. |
| `assets/fonts/` | Manrope (self-hosted) and its SIL Open Font License. |
| `course.example.yml` | A commented skeleton of `course.yml`. |
| `.gitignore` | Blocks files whose names look like solutions, keys or exams. |
| `skill/SKILL.md` | A Claude Code skill that carries the workflow and design rules (see below). |

## Start a new course site

1. Assemble the public materials in a `publish-material/` folder (Markdown + PDF + notebooks, README,
   licenses), with no keys, solutions or exams.
2. Create an empty GitHub repository for the course.
3. Copy the course materials and this template's `tools/`, `assets/` and `.gitignore` into it.
4. Copy `course.example.yml` to `course.yml` and fill it in.
5. Build, check, push, then turn on Pages (Settings → Pages → Deploy from a branch → `main` / root):

```bash
pip install pypandoc_binary pyyaml
python3 tools/build.py
```

The build stops if a file referenced in `course.yml` is missing, or if a file name looks like a
solution, key or exam.

## Updating the engine in a course

Copy `tools/build.py` and `assets/` from this template into the course repository, rebuild,
and check the site before pushing. Never put course-specific text in the engine.

## Using the Claude Code skill

`skill/SKILL.md` tells Claude Code how these sites are built and what the instructor prefers, so a
new session needs one sentence ("Publish the ISYE 671 publish-material folder as a course site in
repo ISYE671-Sp26").

The skill is uploaded to the instructor's claude.ai account, which syncs it to every computer where
Claude is signed in; nothing is installed per computer. This file is the reference copy. To change the
skill, edit `skill/SKILL.md` here, zip the folder as `course-site/SKILL.md`, and upload the zip again on
claude.ai; restart the Claude app to pick it up.

## License

Engine code (`tools/`, `assets/style.css`): [MIT](LICENSE). Manrope: SIL Open Font License 1.1
(`assets/fonts/OFL.txt`).
