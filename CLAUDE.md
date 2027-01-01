# CLAUDE.md: Security

Instructions for any assistant (or person) editing this repository.

## Standing rules from the owner

1. **The last page is always the references page.** `sources.md` stays the final entry of `_data/nav.yml`. It is
   generated from `_data/sources.yml`; add a source there and its id to the `src` list of the page that uses it.
2. **The appearance selector is a paint-palette icon, icon only.** Never a label, never "Aa".
3. **Content comes first.** Every chapter has at least one figure and one live lab, "In short", "Check yourself", a summary
   for a ten-year-old with something to try, links to the other guides, and its sources. All of this is front matter.
4. **Nothing appears out of nowhere.** The Big Picture comes first. New terms go in `_data/glossary.yml`.
5. **Numbers are honest.** A number was printed by an example that ran, recorded from a real run, computed in the lab, or cited.
   A lab that simplifies or assumes says so.
6. **Plain words.** Short sentences, no hype, no emoji, no small capital labels over headings.

## Build and check

```bash
bundle exec jekyll build --baseurl /security       # LC_ALL=C.UTF-8
python3 tools/build_labs.py                                   # labs.md lists every lab
python3 tools/check_site.py                                   # structure, ids, links, sources-last, palette icon
python3 tools/run_snippets.py --check                         # needs cryptography argon2-cffi fickling torch scikit-learn
python3 tools/run_elements.py --check                         # the examples of the periodic table
node tools/shoot.js http://localhost:4000/security # render every page at two widths (Playwright)
```

`run_snippets.py` runs a `python` or `bash` block that is followed at once by a `text` block. Without `--check` it writes the
output into the page. Blocks that start with `# timed` run alone, and only the pattern of their output is compared.

## Layout

- **Defensive only.** Explain an attack as far as it is needed to prevent it. No working exploit against real software.
- Attacks on models run against the small net of this guide (`tools/make_data.py`, `code/`). Incidents are cited from the reports of those concerned.
- Identity: a banknote, burgundy guilloche.
- 20 chapters and two appendices; numbers and order are in `_data/nav.yml`, words in `_data/glossary.yml`, the periodic table in
  `_data/elements.yml` (outputs in `elements_out.json`).
- `assets/js/figs.js`: figures (`data-fig`). `labs.js`: labs (`data-lab`). `bigpic.js`: the sixteen panels. `data.js`: recorded numbers.
- `assets/js/{viz,more,kit}.js` and `assets/css/{kit,more}.css` are shared by JAX Essentials, Export, Security, Computational
  Photography and Hugging Face: change them everywhere at once. `site.css` is this guide's identity.

## The film

- `video.md` with `_data/video.json` (scenes, captions) and `assets/video/`. The film has a script of its own and does not repeat the
  Big Picture. `tools/film/` holds the script and the Blender scenes; how to render it is at the top of `tools/film/make.py`.

## Footer bar and search tags

- `assets/js/footbar.js` adds Star, Bookmark, Share, Cite and the visitor count after the feedback link. The file is the same
  in every guide: change it everywhere at once.
- `_includes/seo.html` writes the canonical address, preview card and citation tags. The preview picture is
  `assets/social.png` (1200 × 630, a screenshot of the home page): retake it after a redesign.

## Languages

- The chapters are written in English only. `assets/js/i18n.js` shows them in Chinese, block by block, from the generated dictionaries in
  `i18n/zh/`. It is the same file in every guide: change it everywhere at once. Never edit a dictionary by hand.
- After an edit the changed paragraph shows in English until the dictionaries are made again. How:
  `scripts/guides-i18n/README.md` in `divine-benevolence.github.io`.
- `translate="no"` on an element keeps it, and all inside it, in English.
