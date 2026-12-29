# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Documentation site for STEPSS (Static and Transient Electric Power Systems Simulation), built with **Astro 7 + Starlight 0.41**. Deployed to GitHub Pages at https://stepss.sps-lab.org/. Repo: `SPS-L/stepss-docs`.

## Commands

| Command | Purpose |
|---------|---------|
| `npm install` | Install dependencies (required after clone or dependency changes) |
| `npm run dev` | Start dev server (http://localhost:4321) |
| `npm run build` | Build static site to `dist/`, **the only validation step** |
| `npm run preview` | Preview production build locally |

There are no tests or linters configured. **Always run `npm run build` after changes**: it catches broken links, bad frontmatter, MDX syntax errors, and missing imports.

## Architecture

- **Content**: All documentation lives in `src/content/docs/` as `.md` or `.mdx` files. URL slugs map directly from file paths (e.g., `user-guide/network.md` → `/user-guide/network/`).
- **Sidebar/Navigation**: Defined entirely in `astro.config.mjs` under the `sidebar` array. New pages **must** be registered there with their `slug` to appear in navigation. The sidebar supports nested `items` arrays for sub-sections.
  - Keep the tree **two levels deep at most**, and never create a group holding a
    single page. The nested groups all exist because one page had become a
    reference too long to scroll. Four are model families, each a section index
    plus one page per sub-family: `Exciters` (`models/exciters/`), `Governors`
    (`models/governors/`), `Injectors` (`models/injectors/`) and `Discrete
    Controllers` (`models/discrete-controllers/`). They are `collapsed: true` so
    the sidebar opens only the one being read. The fifth is `CODEGEN Blocks`, a
    nine-page reference. The old single-page URLs (`/models/ieee-exciters`,
    `/models/custom-exciters`, `/models/ieee-governors`, `/models/custom-governors`,
    `/models/custom-injectors`) are kept as redirects because test systems,
    notebooks and the video scripts link to them, and so are
    `/models/exciters/ieee-ac-dc` and `/models/governors/ieee`, the pages the IEEE
    Std 421.5-2016 and PES-TR1 families replaced.
  - A sidebar `label` that differs from the page's own `title` shows up as two
    names for one page (sidebar vs breadcrumb). Only diverge deliberately, as with
    the deliberately-shortened model page labels.
  - Each section with more than about four pages gets an index page at the section
    root (`models/index.md`, `test-systems/index.md`). Link to **that**, never to an
    arbitrary member page standing in for the section.
- **Styling**: Custom theme overrides in `src/styles/custom.css` (blue accent, Inter/JetBrains Mono fonts).
- **Version label**: the `v3.84`-style label beside the GitHub icon in the header names the STEPSS release the site documents and links to the changelog. It comes from `src/version.mjs` through the `SocialIcons` override in `src/components/`, and is bumped by hand once the pages match a new release: no workflow updates it, so a release that changes nothing here still needs the one-line bump.
- **Math**: KaTeX via `remark-math` + `rehype-katex` + `starlight-katex`. Use `$...$` inline and `$$...$$` display.
- **Images**: Diagrams (SVGs) go in `public/images/` and are referenced as absolute paths (`/images/foo.svg`). Use `<img src="/images/..." alt="..." style="width:60%" />` for sizing control. Logos/icons are in `src/assets/`.
- **Static files**: PDF user guide, CNAME, and favicon in `public/`. `public/stepss_docs.pdf` is a copy of the compiled `stepss_doc.pdf` from the `stepss-userguide` repo; refresh it whenever the user guide is rebuilt.

## Content Conventions

### No em-dashes

Use ordinary punctuation (comma, colon, semicolon, parentheses, or a new
sentence) instead of an em-dash (U+2014). This is house style across every
`stepss-*` repo. Check with:

```sh
grep -rnP '\x{2014}' src CLAUDE.md README.md astro.config.mjs
```

It must come back empty. En-dashes (U+2013) are fine
where they belong: numeric ranges (`g1–g20`), and compound names such as
Newton–Raphson and lead–lag.

### Helios is the power flow, and the Python package is `stepss`

The power-flow engine is **Helios**. The Python distribution is **`stepss`**.

**Two names are banned outright from this site: PFC and PyRAMSES.** Not as a live
alternative, not as a deprecated one, not as a `pfc` executable, not as a
migration note, not as a historical aside, and not as a redirect. Write as though
neither ever existed. This is a hard rule from the project owner, and it is
stricter than what this file said before: a "Historical Note: PFC" section on
`user-guide/power-flow.md`, a succession paragraph on
`getting-started/overview.md`, and a `/user-guide/pfc` redirect were all removed
to satisfy it.

A reader arriving with a case built for the old power flow is served by the
current [Power Flow](/user-guide/power-flow/) reference, which documents the
format that is read today. A reader arriving with old Python code is served by
the retired distribution's own PyPI page, not by this site.

Check with:

```sh
grep -rniE 'pfc|pyramses' src astro.config.mjs README.md
```

It must come back empty. When removing a URL that other repos link to, repoint
the links in those repos first: dropping the `/user-guide/pfc` redirect required
fixing three references in stepss-helios (`README.md` twice,
`docs/architecture.md` once) so they would not 404.

### Eigenanalysis is in the engine, and MATLAB is not part of STEPSS

Small-signal analysis is performed by RAMSES itself, triggered by the `EIG`
disturbance or the `run_ssa` C entry, and documented on
`user-guide/eigenanalysis.md`. In STEPSS GUI it is the **Small-signal stability
analysis** half of the Analysis tab.

**MATLAB support for small-signal analysis was removed, and no reference to it is
to be kept.** No `ssa(...)` call, no `matlab` code fence, no MATLAB version
prerequisite, no QZ/ARPACK/JDQR method menu, and no note explaining that such a
tool used to exist. The `stepss-eigenanalysis` repository is an archived,
historical project and is not to be mentioned anywhere on the site, the
repository index and the licence table included.

The ban is on **that tool**, not on the word. MATLAB mentions unrelated to it are
fine and two are load-bearing: Helios exports a `.m` file
(`python/helios.md`, `user-guide/power-flow.md`), which is an output format rather
than a dependency and needs no section or caveat of its own; and
`developer/user-models.md` notes that the exponent operator is `**` and not `^` as
in MATLAB, which is a genuine syntax warning for readers arriving from there.
`models/synchronous-machine-param-conversion.md` linking `Sync_mach_Octave`, a
parameter-conversion reference implementation, is likewise unrelated.

The `JAC` disturbance stays documented. It exports the raw matrices and is a
different feature from `EIG`, which analyses them.

**`EIG` takes a basename and nothing else, and its two former parameters are
not to be documented as options.** From RAMSES 3.79 the engine writes every
mode into all three results files: `real_limit` became a live control in the
results window (`user-guide/eigenanalysis.md`, "Filtering and zooming"), and
`pf_threshold` became the `$PF_THRES` solver setting, owned by
`user-guide/solver-settings.md`. The Analysis tab has no threshold fields, so
do not describe any on `gui/interface.mdx`. Both parameters appear on this site
only as one row of the refusal table on `user-guide/eigenanalysis.md`, because a
`.dst` still carrying either is refused rather than ignored and a reader hitting
that needs to be told what to do.

Check with:

```sh
grep -rniE '\bssa\(|requires matlab|R20[0-9][0-9][ab]|QZ|ARPACK|JDQR' src
```

It must come back empty. A bare `grep -rni matlab src` is **not** the test: it has
legitimate hits.

### The Python package is `stepss`, and has no other name here

The Python API lives under `/python/` and the PyPI distribution is `stepss`,
starting at version 3.59. The package's former name is deliberately absent from
this site: no page mentions it, and no redirect serves its old URLs. Do not
reintroduce either when writing about installation, version pinning or
migration. A reader arriving with older code is served by the PyPI page of the
retired distribution, not by this site.

### Frontmatter
Every page requires YAML frontmatter with `title` and `description`. The landing page (`index.mdx`) additionally uses `template: splash` with a `hero` block.

### MD vs MDX
- Use `.md` for pages with only Markdown, math, and HTML `<img>` tags. Starlight's `:::note`, `:::tip`, `:::caution` directive syntax works in plain `.md` files.
- Use `.mdx` when you need Starlight components (`<Tabs>`, `<TabItem>`, `<Steps>`, `<Card>`, `<CardGrid>`, `<Aside>`). These **must** be imported at the top: `import { Tabs, TabItem } from '@astrojs/starlight/components';`
- Bare curly braces in `.mdx` must be escaped (`{'{'}`) to avoid JSX parsing errors. This is a common build failure cause.

### Domain content patterns
- Data format documentation follows a consistent structure: concept explanation → circuit/block diagram (SVG) → data format code block → parameter table with Field/Description/Unit columns.
- Model reference pages carry one section per model, in this order: scientific
  description (with a block-diagram SVG where one exists), parameter table, then
  a usage example showing a RAMSES data-file excerpt. `models/exciters/generic.mdx`
  is the reference implementation for hand-written pages; match it when adding a model.
- **The eight IEEE pages are generated, not written.** `models/exciters/ieee-dc.md`,
  `ieee-ac.md`, `ieee-st.md`, `stabilizers-limiters.md` and
  `models/governors/ieee-steam.md`, `ieee-gas.md`, `ieee-hydro.md`, `other.md` come
  from `tools/make_ieee_pages.py`, which reads each model's CODEGEN source in
  stepss-ramses (header comments, `%data` names, descriptions and units), the
  sample data of the RAMSES test harnesses and the Annex H tables transcribed in
  the script, and copies each source to `public/downloads/models/`; the page
  links that download and does not show the source inline. Sentences that every
  model source repeats (the stabilizer and limiter slots, the 0.005 s lead-lag
  rule) are listed in `COMMON_SENTENCES`, removed from the sections and stated
  once in the page intro.
  Each model's block diagram is drawn by `tools/ieee_exc.py`, `ieee_slots.py` and
  `ieee_tor.py` (helpers in `ieee_diagrams.py`), written to `public/images/models/` by
  `tools/make_diagrams.py` and checked by `tools/check_diagrams.py`, which must report
  0 findings; the page script embeds a diagram whenever its SVG exists. The diagrams
  are drawn from the model source, mark the stabilizer and limiter input locations
  (a) to (d) in the accent colour, and link to their full-size SVG.
  The text under each diagram is a short list, not the model source's header
  comments, which are written for the maintainer (figure, footnote and table
  numbers of the standard, reasons behind the implementation). It merges two
  sources: the model's entry in `tools/ieee_prose.py` (what each switch does,
  which data remove a part, what the initial operating point must satisfy) and
  the diagram's notes (the formulas of its blocks), which `notes()` in
  `ieee_diagrams.py` collects rather than draws, because at page width an 11 px
  note shrinks to about 7 px. When a model source changes, check its
  `ieee_prose.py` entry by hand: nothing derives one from the other, and a fact
  stated in both places shows up twice on the page.
  Edit the model source or the script and rerun it
  (`python3 tools/make_ieee_pages.py ../stepss-ramses`); an edit to the page is
  lost on the next run. The anchors (`#ac1c`, `#pss2c`, `#tgov1`) are the URLs the
  model sources print in their headers, so a section must never be renamed on
  its own.
- `<Tabs>`/`<TabItem>` are used **within** a usage example (data file vs notes),
  not to group model variants. Pages that need no components are `.md`.
- On every model page each usage example is folded: the code fence sits in
  `<details><summary>Show the data record</summary>`, with a blank line on each
  side of the fence, and any sentence introducing the record stays outside. The
  one-value-per-line records tripled the height of a model page, and the fold is
  what keeps a family page readable. `tools/from_docs.py` in stepss-userguide
  strips the wrapper for print, so keep the summary text exactly as written. Where
  the example sits in `<Tabs>`, the fold goes inside the data-file tab.

### One owner per topic

Every fact has exactly one page that states it; every other page links to that
page. The site previously carried the model-name rosters in eight places and
documented THEVEQ, IMPLOAD, LTC, RT and SIM_MINMAX* twice each, and the copies
drifted into contradicting one another on version floors, units and file counts.

The division that holds today:

| Topic | Owner |
|---|---|
| Record **syntax** (`SYNC_MACH`, `INJEC`, `IMPLOAD`, `TWOP`, `DCTL`) | `user-guide/dynamic-models.md` |
| Which model names exist | `models/index.md` |
| Names removed in 4.00 and their replacements | `resources/migrating-4-00.md` |
| A model's parameters, equations, examples | its family page under `models/` |
| Power-flow records, settings, menu, run outcome | `user-guide/power-flow.md` |
| The `.cfg` scenario file | `gui/scenario-file.md` |
| The Python API for any of the above | the matching `python/` page |

Before adding a table or explanation, check whether its owner already has one. If
you find the same fact in two places, delete one and link instead. A tutorial page
(`quickstart`, `examples`) shows one path and links out; it does not carry
reference tables.

### URAMSES is internal and is not documented here

URAMSES, the kit RAMSES user models are compiled against, is an internal part of STEPSS GUI (and, later, of `stepss`), driven by the **Compile** button on the Codegen tab. The site has no page, section, repository entry or licence row for it, and does not name it: building a model is described as the GUI's Compile step, owned by `developer/user-models.md` and `gui/interface.mdx`. Check with `grep -rni uramses src astro.config.mjs README.md`, which must come back empty. The old `/developer/uramses/` URL was removed without a redirect.

### The mailing list is announcements only; engine reports go to this repo's issues

`stepss-list@googlegroups.com`, a public Google Group named "STEPSS
Announcements", carries release announcements and project news. Only its owners
and managers can post (set on 2026-12-07), so a subscriber's message, including
a reply to an announcement, is rejected. Per the rule above,
`resources/mailing-list.mdx` owns every fact about it: the address, the two
subscribe routes, where questions go instead, and the mail commands. The Quick
Links card on the landing page, the hero button and the sidebar entry under
Resources are links to that page, never second copies.

Three things about it are load-bearing and easy to undo by accident.

**Subscribing by email needs no Google account, which is why two routes are
documented rather than one.** An empty message to
`stepss-list+subscribe@googlegroups.com` subscribes any address, `+unsubscribe`
leaves, and `+owner` reaches the owners alone. Pressing Join on the group page
instead requires signing in to Google, which many institutional addresses cannot
do, so do not reduce the page to the web link because one card looks tidier than
two.

**Engine questions and problems go to the stepss-docs issue tracker, not to the
list.** `stepss-ramses`, `stepss-helios`, `stepss-Codegen`,
`stepss-dyngraph`, `stepss-license-gen`, `stepss-test-systems` and
`stepss-videos` are private repositories; the interfaces and the packaging
repositories are public. That split is why the page routes reports by component:
RAMSES, Helios and CODEGEN to `SPS-L/stepss-docs/issues`, each public component
to its own tracker, and confidential cases to `stepss@sps-lab.org`. Do not point
readers back at the list for support, because posting there is closed.

The tracker enforces that routing itself through issue forms in
`.github/ISSUE_TEMPLATE/`: engine problem, question and documentation error,
with blank issues disabled and `config.yml` sending GUI, Python-package and
confidential reports elsewhere. The engine form makes the reporter tick that
nothing attached is confidential. The forms restate the routing for people who
never open the site, so a change to `resources/mailing-list.mdx` means checking
them in the same pass. GitHub validates the forms only after a push: open
**New issue** on the repository and confirm all three appear with no error
banner.

**The group's custom email footer hard-codes the site root**,
`https://stepss.sps-lab.org`, and Google appends it to every message the list
delivers. Moving the root breaks a link in mail that has already been sent and
in a public archive where it cannot be corrected, and nothing in this repository
will report the breakage.

### Model pages follow the RAMSES code

This site documents an engine it does not contain. **`stepss-ramses` is the
authority for every factual claim on a model page**. Never write one from a
paper, from another simulator's manual, or from an older revision of this site.
Check it against the source before publishing:

| Claim | Source of truth |
|---|---|
| Name valid in a `.dat` file | the `case(...)` labels in `src/devices/usr_<kind>_models.f90`, plus the built-in `select case` in `src/devices/<kind>_model.f90` |
| Parameter names and their **order** | the `parname(...)` assignments under `case (define_var_and_par)` in the model's `.f90` |
| Number of data vs additional parameters | `nbdata` / `nbaddpar` in the same block |
| Observables | `obsname(...)` under `case (define_obs)` |
| Whether a model is compiled at all | `MODEL_DIRS` in `build/Makefile.gfortran`. |

Three traps this has produced before:

- **A model's subroutine name is not necessarily a valid data-file name.** They
  are two separate strings and they did diverge: `TGOV1` was implemented by
  `tor_TGOV1D` up to 3.88, and writing `TGOV1D` in a data file failed. Section
  headings carry the data-file name only (`## LTC: Load Tap Changer`), never the
  subroutine name, so check that name against the `case(...)` labels before
  writing the heading.
- **Compiled ≠ reachable.** A model can be in the library yet registered under
  no name (`tor_gasturbm`, `tor_govclasm`, `tor_govhydr`, `tor_govnuc`). Those
  are not listed on the site at all.
- **The `.txt` model description can disagree with the generated `.f90`.** The
  `.f90` is what runs, so document that; but a disagreement is usually a bug in
  the `.f90`, so report it rather than just writing it down. `tor_ENTSOE_simp`
  reported its additional parameter as `Tm0` where the `.txt` said `C`, and the
  same block was missing `parname(1..6)` altogether, fixed in RAMSES rather
  than documented around.

### The site describes the current release, for its users

The site documents the current release only, as it behaves for a person using
it. Do not add version floors ("since 3.79", "callable since", "available from"),
changelog or migration narration, the reasons behind a design decision, exit
codes, or implementation details: internal variable indices (`w(n)`, `prm(n)`,
`nbxvar`), Fortran snippets, subroutine and module names, or source paths in the
engine repositories. Version history belongs in `resources/changelog.md`; the names
removed in 4.00 live on `resources/migrating-4-00.md`, and nowhere else. A model
parameter that can be changed during a run is named, with the `CHGPRM` record
that changes it, not located by its index.

## Deployment

GitHub Actions auto-deploys on push to `main` (`.github/workflows/deploy.yml`). PRs get a build check (`.github/workflows/pr-check.yml`). Both use Node 22. A STEPSS release also starts it (`repository_dispatch` from stepss-java-ui, with a daily schedule as a fallback): `tools/make_changelog.py` then adds the notes of each release that `resources/changelog.md` does not have yet, and the run commits the page. Entries already there are never rewritten, so they can be edited by hand. Every new entry is reviewed, see the next section. Manual deploys via `workflow_dispatch`.

### Review every new changelog entry

The run copies the release notes as they are, so an entry is not finished until it has been rewritten and reviewed. Do this for each release, on the day it is published:

1. Rewrite the entry in `resources/changelog.md`. Each bullet stands on its own and tells the reader three things: what was wrong or what is different, as seen in the results, the GUI or a script; which cases it concerns, naming each record, setting or model by what it does; and what to do, if anything. One or two short sentences.
2. Leave out what a user cannot notice or act on: causes in the code, exit codes, measurements, commit titles, packaging, and how versions are numbered. Drop a change that no user would notice.
3. Check every statement against the notes of the engine release or the source. Do not shorten a note to its condition: "Branches open at one end, with `$NET_FREQ_UPD T`" says nothing, because it does not say what happened to them.
4. Have a sub-agent that has not seen the work review the entry, with only the page, the original notes and these rules. It reads as a user who knows power systems but not the source, and reports each bullet that is unclear alone, useless, or not supported by the notes. Fix what it reports before pushing.

Write the release notes of the engines and the commit titles of the two interfaces in the same way, because they are what gets copied.
