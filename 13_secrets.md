---
title: Secrets
dek: Keys and tokens leak in boring ways. They stand in a notebook, in a Git history, in a log. The best secret is one that does not exist.
sum:
  - "In this order: have no secret (workload identity), have a short-lived one, have one in a secret manager. Never one in code."
  - "If a secret was in a public repository for one second, it is **stolen**. Replace it first, clean up afterwards."
  - "Scan before the commit and on the server. Patterns find known formats, entropy finds the rest."
  - "Logs, notebooks, error messages and prompts are where secrets hide in ML teams."
near:
  - { u: "software/12_configuration_management", t: "Software: Configuration", w: "Settings, environments and where the line to secrets runs." }
  - { u: "software/02_version_control_with_git", t: "Software: Git", w: "Why deleting a file does not delete it." }
  - { u: "huggingface/", t: "Hugging Face", w: "Tokens for the Hub, and which rights they need." }
quiz:
  - { q: "You committed a cloud key and pushed. You notice after a minute. What is the first step?", a: "Revoke the key at the provider. Bots read public commits within seconds. Rewriting the history comes later, and it does not bring the key back." }
  - { q: "Why are environment variables better than code, but still not good?", a: "They are not in Git. But every child process inherits them, crash reports copy them, and `/proc` shows them to programs of the same user. A file that only the service can read, or a call to a secret manager, is better." }
  - { q: "What does rotation protect against?", a: "Against thefts that nobody noticed. A key that is valid for an hour is worthless tomorrow, no matter who has it." }
ten: |
  You write your secret password on a piece of paper so that you do not forget it. You put it in your trouser pocket. The trousers go into the wash. Your brother finds the paper. Was he looking for it? No. It was simply lying there.

  Most secrets are lost in this way. So the best thing is not to need any paper. And if someone has seen it, you do not try to make them forget. You change the password.
try: "Walk through your home and look for secrets that are lying about: Wi-Fi password, spare key, PIN. Who could find them? Where would be a better place?"
src: [gh-secret-scan, pypi-tp, vault, nist-63b, pypi-litellm, owasp-cheats]
---

## Finding them first

```python
import math, re
from collections import Counter

PATTERNS = {"AWS access key": r"\bAKIA[0-9A-Z]{16}\b", "GitHub token": r"\bgh[pousr]_[A-Za-z0-9]{36}\b", "Hugging Face token": r"\bhf_[A-Za-z0-9]{34}\b",
            "private key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----"}
def entropy(s): return -sum(n / len(s) * math.log2(n / len(s)) for n in Counter(s).values())

def scan(text):
    for no, line in enumerate(text.splitlines(), 1):
        for name, rx in PATTERNS.items():
            if re.search(rx, line): yield no, name
        for s in re.findall(r"['\"]([A-Za-z0-9+/_\-]{24,})['\"]", line):
            if entropy(s) > 4.0 and not any(re.search(rx, line) for rx in PATTERNS.values()): yield no, f"looks random ({entropy(s):.1f} bits per character)"

notebook = '''model = "sentence-transformers-all-MiniLM"
aws_key = "AKIAIOSFODNN7EXAMPLE"
db_password = "9vT2xQ7mLr4KpZ8wNc3HsY6b"
note = "aaaaaaaaaaaaaaaaaaaaaaaaaaaa"
'''
for no, what in scan(notebook): print(f"line {no}: {what}")
```
```text
line 2: AWS access key
line 3: looks random (4.6 bits per character)
```

(The AWS key is the example from Amazon's documentation.) Known formats are found by pattern, unknown ones by **entropy**: a random string has more surprise per character than a word. Real tools such as gitleaks or TruffleHog know hundreds of formats and ask the provider whether the key works. Put one into a pre-commit hook, and switch on **push protection** on GitHub, which refuses the push.

<div class="lab" data-lab="entropy"></div>

## Where they leak in ML teams

- **Notebooks.** The cell with the key was deleted, the output with the key is still in the file.
- **Experiment trackers.** `wandb.config.update(os.environ)` uploads everything.
- **Container layers.** Deleted in layer 7, still there in layer 5.
- **Logs and traces.** A failed request is logged together with its `Authorization` header.
- **Prompts.** A system prompt with an API key in it will be read aloud sooner or later.
- **Training data.** Models repeat keys that were in the scraped code.

## The ladder

<figure class="plate" data-fig="ladder"><figcaption><b>From worst to best.</b> Each step up shortens the time in which a stolen secret is of any use.</figcaption></figure>

The top step is becoming normal. A pipeline that publishes to PyPI needs no token:

```yaml
# .github/workflows/release.yml
permissions:
  id-token: write            # this job may ask GitHub to confirm who it is
jobs:
  publish:
    environment: release     # a person has to approve
    steps:
      - uses: actions/checkout@9f698171ed81b15d1823a05fc7211befd50c8ae0      # a commit, not a tag
      - run: uv build && uv publish --trusted-publishing always
```

GitHub signs a statement saying which workflow is running. PyPI checks it and returns a token that is valid for 15 minutes.

## When it has happened

1. **Revoke** the key and make a new one. Now, not after the meeting.
2. **Look** at what was done with it: the provider's access log since the leak.
3. **Remove** it from the code and, if worthwhile, from the history.
4. **Ask why** it was possible, and move that system one step up the ladder.

```python
class Secret:
    """A value that does not end up in logs by accident."""
    def __init__(self, value): self._v = value
    def reveal(self): return self._v
    def __repr__(self): return "Secret(****)"

config = {"url": "https://api.example", "token": Secret("tok_live_12345")}
print("log line:", config)
print("used on purpose:", config["token"].reveal()[:4] + "…")
```
```text
log line: {'url': 'https://api.example', 'token': Secret(****)}
used on purpose: tok_…
```
