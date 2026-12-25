---
title: How attacks unfold
dek: A break-in is not one brilliant trick. It is a chain of ordinary steps over hours or weeks. Defence means having a chance at every link.
sum:
  - "The usual phases: look around, get in, stay, gain rights, move on, take or destroy."
  - "**MITRE ATT&CK** lists the known techniques of each phase, **ATLAS** does the same for attacks on AI systems."
  - "**Defence in depth**: several imperfect layers. If each stops 80 percent, three independent ones let through less than one in a hundred."
  - "Independent is the hard word. Two locks with the same key are one lock."
near:
  - { u: "software/13_logging_monitoring_and_observability", t: "Software: Observability", w: "What you need in order to see the chain." }
  - { u: "hardware/", t: "Hardware Engineering", w: "Redundancy, where failures really are independent." }
quiz:
  - { q: "Why is it worth protecting the inside when the outside is well guarded?", a: "Because sooner or later somebody gets in. Then it matters whether they find one machine or all of them. Small rights and separated networks turn a disaster into an incident." }
  - { q: "Two filters each stop 90 percent. Together they let 10 percent through. How can that be?", a: "They fail in the same cases. Both look for the same thing, for example the same word list, so the second adds nothing." }
  - { q: "Which phase gives the defender the most time?", a: "Between getting in and doing damage. Moving on and gaining rights make noise. If you look, you can notice them." }
ten: |
  A burglar does not simply appear in the living room. He walks round the house and looks. He finds a window that is not shut. He climbs in, looks for the key to the other rooms, and only then for the money.

  At every step something could stop him: a light in the garden, a closed window, a dog, a locked cupboard, a neighbour who calls. None of these is perfect. But he has to get past all of them, and you need only one that works.
try: "Hide a sweet and let someone look for it. Build in three obstacles that are not alike. Which one took the longest? Which was useless?"
src: [attack, atlas, dbir-26, killchain, pypi-litellm, swiss-cheese]
---

## A real chain

In March 2026 a widely used Python package for language models, `litellm`, contained code that stole passwords and keys. The report of the Python Package Index shows how it came about.

<figure class="plate" data-fig="chain"><figcaption><b>Five links.</b> Nobody broke into the project itself. A tool in its build pipeline had been compromised some days before.</figcaption></figure>

The versions were online for 2 hours and 32 minutes. They were downloaded over 119,000 times, because between 40 and 50 percent of all installations simply took the newest version. Each link of the chain has a well-known remedy: pin tools to a fixed version, publish without long-lived tokens, wait a few days before using new versions. One would have been enough.

## The usual phases

| Phase | What happens | Where you can break it |
| --- | --- | --- |
| Look around | scan addresses, read GitHub, look for names | show less, find your own leaks first |
| Get in | known vulnerability, stolen login, a supplier | updates, passkeys, pinned versions |
| Stay | new accounts, scheduled jobs | compare with what should be there |
| Gain rights | keys on the disk, wide permissions | no keys on disks, small rights |
| Move on | from machine to machine | separated networks, short-lived identities |
| Act | copy data, encrypt, mine coins on GPUs | limits, alarms, backups |

**MITRE ATT&CK** is the large catalogue of these techniques, with a number for each. It helps to speak precisely and to see gaps: for which techniques would we have an alarm? Its younger sister **ATLAS** covers machine learning: poisoned data, copied models, prompt injection.

## Many thin layers

```python
import random
random.seed(1)

def gets_through(layers, shared, n=200_000):
    """Each layer stops an attack with its own chance. `shared` is the share of attacks that beat every layer in the same way."""
    hits = 0
    for _ in range(n):
        if random.random() < shared: hits += random.random() > max(layers)
        else: hits += all(random.random() > p for p in layers)
    return hits / n

for name, layers in (("one very good layer", [0.95]), ("three ordinary ones", [0.8, 0.8, 0.8])):
    for shared in (0.0, 0.5):
        print(f"{name:22} common blind spot {shared:4.0%}: {gets_through(layers, shared):6.2%} get through")
```
```text
one very good layer    common blind spot   0%:  4.99% get through
one very good layer    common blind spot  50%:  5.03% get through
three ordinary ones    common blind spot   0%:  0.80% get through
three ordinary ones    common blind spot  50%: 10.35% get through
```

Three ordinary layers beat one excellent one, as long as they fail for different reasons. If half of the attacks slip past all of them in the same way, most of the advantage is gone. So choose layers of **different kinds**: one that prevents, one that limits, one that notices.

<div class="lab" data-lab="depth"></div>

## Assume it has happened

The most useful change of view is a small one. Do not ask only "how do they get in?" but also "suppose this laptop, this container, this token now belongs to somebody else. What can they do?" The answer is called the **blast radius**. If one token opens everything, the best door does not help you.
