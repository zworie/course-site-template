---
name: course-site
description: Build, update or restyle one of Ziteng Wang's open course websites on GitHub Pages from a course's publish-material folder, using the shared engine in zworie/course-site-template. Use when asked to publish course materials as a website, start a site for a new course, update a course site after materials change, or change a course site's look.
---

# Course website (GitHub Pages)

Ziteng Wang publishes open course materials as static websites. One shared engine
(`zworie/course-site-template`) serves every course; each course repository holds its materials
plus one `course.yml`. Working example: `zworie/ISYE504-F26`, live at
https://zworie.github.io/ISYE504-F26/.

## Inputs

- **Source:** the course's `publish-material/` folder (Markdown + PDF + Colab notebooks, README,
  licenses), assembled by the `zw-open-course` skill. Never publish from anywhere else.
- **Repository:** a GitHub repo the instructor has already created (`zworie/<COURSE>-<TERM>`).
  Claude has no `gh` CLI; push over SSH (`git@github.com:zworie/...`). If the repo does not exist,
  ask the instructor to create it (empty) and wait.

## Rules the instructor has set

- **No local git copy.** Clone into the session scratchpad, work there, push. Nothing is written into
  the course folder except what the instructor asks for.
- **Never publish** keys, solutions, exams, practice exams, rubric internals, `CLAUDE.md`, planning
  files, or real license credentials. The engine's `FORBIDDEN` filter and `.gitignore` are a safety
  net, not a substitute for looking. Notebooks keep `YOUR-AMPL-LICENSE-UUID`.
- **Show a short outline and wait for a go-ahead** before building a new site or a redesign.
- **New sites and redesigns go on a branch**; merge to `main` only when the instructor says so.
  Small content updates the instructor asks for go straight to `main`.
- **Never edit the engine for one course.** Course text lives in `course.yml`. An engine improvement
  goes into the template first, then is copied into course repos.
- **Keep README copies in step:** if the repo README changes, mirror it into `publish-material/README.md`
  (and the reverse), so the two stay identical.
- **Log every change** in the course's `outputs/what-was-done.md`.
- American English; no em dashes as connectors; never invent facts, numbers or claims for site text
  (e.g., no "takes five minutes" unless a source says so).

## Design decisions (keep unless the instructor asks)

- Colors and font match `zworie/zwang`: white and soft gray (`#f7f8fa`), slate text `#1f2937`,
  muted `#6b7280`, rules `#e5e7eb`, one accent royal blue `#1d4ed8` (hover `#1e40af`), Manrope.
  Light and dark mode; no second accent color, no gradients, no emoji.
- Home page: kicker, title with one accent phrase, a "Based on NIU course ..." note, a one-line lede,
  two buttons, numbered "Start here" steps; then "How to use these materials" with a **Students** card
  and an **Instructors** card (instructors may contact the instructor for homework keys, sample exams
  and keys); a two-part timeline with milestones; four tiles; small fine print.
- Little text on hub pages; detail stays in the syllabus and notes.
- No placeholder blocks for material that is not included (no "Weeks 14–15: not included").

## Workflow: new course site

1. Read `publish-material/` (README, syllabus, every notes file's title and learning objective,
   homework titles, notebook first cells). Check it contains no keys, exams or real license UUIDs.
2. Outline for the instructor: repo, title and accent phrase, the "Based on" note, the parts and weeks,
   homework, resources, what is left out. Wait for a go-ahead.
3. Clone the course repo and the template into the scratchpad. Copy `publish-material/` in
   (`rsync -a --exclude .DS_Store --exclude .git`), then the template's `tools/`, `assets/`,
   `.gitignore`. Write `course.yml` from `course.example.yml`; take week titles and summaries from the
   notes, shortened, never invented.
4. Build: `pip install pypandoc_binary pyyaml` in a scratch venv, then `python tools/build.py`.
5. Verify (below), commit on a branch, push, report, and wait for "merge".
6. After the merge, the instructor turns on Pages (Settings → Pages → `main` / root) if it is a new
   repo; confirm the live URL returns the new page.

## Workflow: update after materials change

Fresh clone into the scratchpad; `rsync` `publish-material/` over it; keep the repo's README if it
differs only by the website lines; update `course.yml` if files were added or renamed; rebuild;
check that only the expected files changed (`git status`); push to `main`; confirm live.

## Verify before every push

- Build finishes; every internal link resolves; every Colab target file exists.
- Preview in the built-in browser at desktop width, 375 px, and dark mode: no horizontal scroll
  (`document.documentElement.scrollWidth` equals the viewport), no console errors, math renders.
- Contrast of any new color pair is at least 4.5:1.
- After pushing, compare the live page with the build (`curl` the page and `cmp`), not a loose grep.

## Gotchas

- Python's `http.server` hangs in the sandbox (reverse-DNS on bind). Preview through
  `preview_start` with a tiny `socketserver.ThreadingTCPServer` script in the scratchpad and a
  temporary `.claude/launch.json`; delete the launch file afterwards.
- In `course.yml`, quote any value containing `: `.
- Pandoc runs with `-yaml_metadata_block`; a `---` rule in notes would otherwise be read as metadata.
- Class names on the home page must not collide with chip kinds (`notes`, `lab`, `hw`, ...).
