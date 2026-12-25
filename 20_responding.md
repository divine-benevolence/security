---
title: Responding
dek: At three in the morning nobody thinks clearly. So decide now who calls whom, what may be switched off, and where the backup is.
sum:
  - "Six phases: prepare, notice, contain, remove, recover, learn. The first and the last are the ones that get skipped."
  - "**Contain** before you clean up. Keep evidence: copy first, then switch off."
  - "A backup that has never been restored is a hope. Practise it, and keep one copy that cannot be deleted online."
  - "There are legal deadlines: 72 hours under the GDPR, 24 hours for a first warning under the Cyber Resilience Act."
near:
  - { u: "training/22_checkpointing_and_fault_tolerance", t: "Training: Fault tolerance", w: "Recovering when nobody attacked." }
  - { u: "software/14_error_handling_and_debugging", t: "Software: Debugging", w: "Finding a cause under pressure." }
  - { u: "export/18_shipping", t: "Export: Shipping", w: "The way back to the previous model." }
quiz:
  - { q: "A server has been broken into. Why not simply install it again at once?", a: "Then you do not know how they got in, what they took, and whether they are elsewhere too. Isolate it, copy disk and memory, and only then rebuild, with the hole closed." }
  - { q: "What is the 3-2-1 rule?", a: "Three copies, on two kinds of storage, one of them elsewhere. Today one adds: one copy that nobody can change or delete, not even an administrator." }
  - { q: "Why should a review after an incident not look for a guilty person?", a: "If people are punished, the next mistake will be hidden. The useful question is why the system made this mistake easy and noticed it so late." }
ten: |
  When the fire alarm goes off at school, nobody starts to discuss. Everybody knows which way to go, where to meet and who counts the children. They have practised it.

  A fire at a computer company looks different, but the rule is the same. Whoever only starts to think when it is burning loses the most important minutes. So they hold a fire drill, even though it is a nuisance and there is no fire.
try: "Make a plan with your family for a power cut: Where is the torch? Who looks after whom? Then switch off the main light and try it. What was missing?"
src: [nist-800-61, gdpr, cra-reporting, pypi-litellm, sre-postmortem, backup-321]
---

<figure class="plate" data-fig="phases"><figcaption><b>Six phases.</b> The circle closes at the end: what you learn becomes part of the preparation.</figcaption></figure>

## One evening, played through

*Alarm: the honeytoken `backup-reader` was used, from an address outside.*

<div class="lab" data-lab="drill"></div>

## A plan that fits on a page

1. **Who decides?** One name and one substitute. This person may switch off production without asking.
2. **How do we talk?** Not in the chat that may have been broken into. A list of phone numbers on paper.
3. **What is the first move?** For each kind of incident three lines: stolen key, taken-over machine, malicious package, leaked data, misbehaving agent.
4. **What do we record?** Time, observation, action, who. From the first minute, in one document.
5. **Who has to be told?** Management, customers, authorities, insurance, with deadlines.

## First moves

| Incident | In the first ten minutes |
| --- | --- |
| Stolen key | revoke it, list what it did since the leak, look for new accounts it created |
| Taken-over machine | cut the network, do **not** switch it off, copy memory and disk |
| Malicious package | stop builds, find where it was installed, treat every secret on those machines as stolen |
| Poisoned model | go back to the previous version, keep the bad one for examination, check hash and origin |
| Agent out of control | withdraw its tools, not only the prompt; stop its queue |
| Ransom | isolate, call the police and specialists, check the backup before anyone talks about money |

## Backups

```python
import hashlib, pathlib, shutil, tarfile

src = pathlib.Path("data"); src.mkdir(); [(src / f"part{i}.bin").write_bytes(bytes([i]) * 5000) for i in range(3)]
fingerprint = lambda d: hashlib.sha256(b"".join(p.name.encode() + p.read_bytes() for p in sorted(pathlib.Path(d).rglob("*.bin")))).hexdigest()[:16]

before = fingerprint(src)
with tarfile.open("backup.tar.gz", "w:gz") as t: t.add(src)
shutil.rmtree(src)                                                       # the bad day
with tarfile.open("backup.tar.gz") as t: t.extractall("restored", filter="data")
print("restored and identical:", fingerprint("restored") == before)
```
```text
restored and identical: True
```

This is a restore test in eight lines. Let something like it run every week and raise the alarm if the last line is not `True`. Attackers look for backups first, so one copy has to be somewhere that even your own administrator cannot delete it: object storage with a retention lock, or a disk in a drawer.

For ML teams the question of what belongs in it is important. Weights and data are large. Often it is enough to back up what cannot be computed again: raw data, labels, the final weights, code, configurations. Everything else can be rebuilt if you know the way.

## Telling others

The law sets deadlines, and they run from the moment you *know*, not from the moment you understand.

- **GDPR:** within 72 hours to the data protection authority if personal data is affected.
- **Cyber Resilience Act:** since 11 September 2026 manufacturers of products with digital parts have to report actively exploited holes and severe incidents. A first warning is due within 24 hours, more details within 72.
- **Contracts** are often stricter.

To your customers, write early, plainly and truthfully: what happened, what was affected, what you are doing, what they should do. The report by the Python Package Index on the `litellm` incident is a good model. It names times and numbers and says what each reader can do now.

## Afterwards

Within two weeks, one hour, everyone who was involved. Four questions: What happened, minute by minute? What went well? Where were we lucky? What do we change, who does it, by when? Write it down and publish it inside the company. An incident from which nobody learns has been paid for twice.
