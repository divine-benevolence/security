---
title: The supply chain
dek: Your project is a hundred lines. What you ship is a hundred thousand, written by people you do not know and fetched by a robot at night. Nobody can read it all, but a lot can be done.
sum:
  - "**Pin** every dependency with its hash. An update is then a decision that somebody makes and sees."
  - "**Wait** a few days before using new versions. Malicious releases are usually found within hours."
  - "**Fewer** dependencies, and none that you cannot name a reason for."
  - "**Provenance**: signed statements about who built a package, from which source. PyPI and npm publish them, and you can check them."
near:
  - { u: "software/09_dependency_and_package_management", t: "Software: Dependencies", w: "Lock files, resolvers and environments." }
  - { u: "export/18_shipping", t: "Export: Shipping", w: "The manifest for a model file." }
  - { u: "software/10_build_systems_and_automation", t: "Software: Build systems", w: "The machine that has all the keys." }
quiz:
  - { q: "`requirements.txt` contains `litellm>=1.80`. What happened on 24 March 2026 to those who installed it?", a: "For two and a half hours they got a version that collected passwords and keys. A lock file with hashes would have kept the old version." }
  - { q: "What is dependency confusion?", a: "Your internal package is called `acme-utils`. Somebody publishes a package with the same name and a higher version number on PyPI. If the installer looks in both places, it takes the stranger's. Use one index that you control, or reserve the name." }
  - { q: "Why is a pinned Git tag for a GitHub Action not enough?", a: "The owner of the repository, or whoever took it over, can move a tag to another commit. A full commit hash cannot be moved." }
ten: |
  You bake a cake. The flour comes from the mill, the eggs from a farm, the sprinkles from a factory far away. You have never met any of these people. If something is wrong with the sprinkles, something is wrong with your cake.

  You cannot check everything yourself. But you can buy from people you know, look whether the packet has been opened, not take the very newest thing on the first day, and leave out what the cake does not need.
try: "Take a packet from the kitchen and read the list of ingredients. Which of them came from another factory? How many people had to do their work well so that you can eat this?"
src: [pypi-litellm, slsa, sigstore, pep-751, openssf-scorecard, uv-docs, npm-shai]
---

## What is really in there?

```python
from importlib import metadata
import re

def tree(name, seen):
    key = re.sub(r"[-_.]+", "-", name).lower()
    if key in seen: return
    try: d = metadata.distribution(name)
    except metadata.PackageNotFoundError: return
    seen[key] = d
    for r in d.requires or []:
        if "extra ==" not in r: tree(re.match(r"[A-Za-z0-9_.\-]+", r)[0], seen)

for package in ("transformers", "torch", "scikit-learn"):
    seen = {}; tree(package, seen)
    files = sum(len(d.files or []) for d in seen.values())
    print(f"pip install {package:13} brings {len(seen):3} packages with {files:7,} files")
```
```text
pip install transformers  brings  33 packages with   5,444 files
pip install torch         brings  25 packages with  18,738 files
pip install scikit-learn  brings   7 packages with   3,713 files
```

Every one of these packages can run code on your machine: when it is imported, and in many cases when it is installed. All of them have the rights that you have.

<div class="lab" data-lab="chainlab"></div>

## Four ways in

<figure class="plate" data-fig="ways"><figcaption><b>Where a package can go bad</b> on its way from an author to you, and what helps at each point.</figcaption></figure>

- **A name that looks right.** `reqeusts`, `huggingface-cli` instead of `huggingface_hub`. Language models invent package names, and people register the inventions. This is called *slopsquatting*.
- **A stolen account.** The maintainer's token is taken, and a new version appears under the right name.
- **A compromised build.** The source is clean, and the package is not. This was the case with `litellm`, and in December 2024 with `ultralytics`.
- **An author who changes.** After two years of good work a helpful stranger builds in a back door, as in `xz` in 2024.

Since 2025 there have also been **worms**. *Shai-Hulud* spread through npm: it stole tokens on developers' machines and used them to infect the packages of those developers.

## What helps

### Pin, with hashes

```bash
uv lock                                  # writes uv.lock: every package, version and hash
uv sync --locked                         # installs exactly that, or fails
pip install --require-hashes -r requirements.lock
```

### Wait

```toml
# pyproject.toml
[tool.uv]
exclude-newer = "P3D"                    # nothing that is younger than three days
```

The Python Package Index itself recommends this **cooldown** since its report on the incident. A malicious version is usually discovered within hours, by scanners and by those who install at once. For security fixes you make an exception.

### Check the origin

A build platform can sign a statement: *this file was built from this commit by this workflow*. The framework for it is called **SLSA**, the signatures come from Sigstore. PyPI shows such **attestations** on the page of a file. If a release that has always come from GitHub Actions suddenly comes from a laptop, that is an alarm.

### Protect your own pipeline

- Actions pinned to a commit hash, `permissions: read-all` as the default.
- Code from strangers' pull requests never runs together with secrets.
- Publishing through Trusted Publishing, with a person who approves it.
- Build machines are thrown away after each job.

## A list of ingredients

An **SBOM** is a machine-readable list of all the parts of a product. Its value shows on the day when a hole is announced in a library and somebody asks: do we have that anywhere? With SBOMs this is a search. Without them it is a week. In the European Union the Cyber Resilience Act will require one for products with digital parts from December 2027.

For models the list should be longer: base model, datasets, code, licences. The format CycloneDX has a section for this, the **ML-BOM**. In practice the model card is often the only trace.
