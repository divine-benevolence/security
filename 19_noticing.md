---
title: Noticing
dek: No wall is perfect, so you need to see when somebody is inside. That takes useful logs, a few good questions, and respect for the arithmetic of rare events.
sum:
  - "Log who did what to which object, when, from where, and whether it was allowed. Never log secrets or whole conversations."
  - "Store logs where the attacked system cannot change them."
  - "Attacks are rare, so even a very good detector produces mostly **false alarms**. Aim for few and useful alarms."
  - "**Honeytokens**, bait that nobody has a reason to touch, are the cheapest detector with hardly any false alarms."
near:
  - { u: "software/13_logging_monitoring_and_observability", t: "Software: Observability", w: "Logs, metrics and traces, also for ordinary faults." }
  - { u: "metrics/", t: "Metrics", w: "Precision, recall and why accuracy misleads for rare things." }
  - { u: "vision/13_anomaly_detection", t: "Vision: Anomaly detection", w: "Finding what has never been seen, in pictures." }
quiz:
  - { q: "A detector finds 99 percent of attacks and is wrong in 1 percent of harmless cases. There is one attack among 100,000 events. How many alarms are real?", a: "About 1 in 1,000. There are 1,000 false alarms for each real one, because the harmless events are so many." }
  - { q: "Why should the logs be on another system?", a: "The first thing a careful intruder does is to delete the traces. If the log is written elsewhere at once, and can only be added to, this does not work." }
  - { q: "What makes a honeytoken so useful?", a: "There is no innocent reason to use it. If the access key from the file `passwords_old.txt` is ever used, somebody has been reading where they should not." }
ten: |
  You suspect that someone is secretly eating the biscuits. You could watch the tin day and night. But then you hear a noise all the time, and it is always only the cat.

  Better: you put a hair across the lid. If the hair is gone, somebody was there. It costs nothing, it never gets tired, and it does not raise the alarm because of the cat.
try: "Build a hair alarm for a drawer: a thread, a bit of flour, a coin on the edge. Did it notice something? Did it also ring when nobody was there?"
src: [axelsson, nist-800-92, attack, canary, dbir-26, sigma-rules]
---

## The arithmetic of rare events

```python
def alarms(events, attacks, found, false_rate):
    real = attacks * found; false = (events - attacks) * false_rate
    return real, false, real / (real + false)

print("events per day  attacks  false-alarm rate   real alarms   false alarms   share real")
for rate in (0.01, 0.001, 0.00001):
    r, f, p = alarms(1_000_000, 10, 0.99, rate)
    print(f"{1_000_000:14,} {10:8} {rate:17} {r:13.1f} {f:14,.0f} {p:12.1%}")
```
```text
events per day  attacks  false-alarm rate   real alarms   false alarms   share real
     1,000,000       10              0.01           9.9         10,000         0.1%
     1,000,000       10             0.001           9.9          1,000         1.0%
     1,000,000       10             1e-05           9.9             10        49.7%
```

This is the **base-rate fallacy**, and it ruins more monitoring systems than any attacker. If a team gets 10,000 alarms a day, it reads none of them. So the false-alarm rate matters far more than the hit rate. Better ten rules that are nearly always right than a thousand that are sometimes right.

<div class="lab" data-lab="base"></div>

## What to write down

```python
import json, hashlib

def event(who, action, what, allowed, ip, **more):
    return {"time": "2026-12-25T03:14:07Z", "who": who, "action": action, "object": what, "allowed": allowed, "ip": ip, **more}

def redact(text):                       # a fingerprint is enough to recognize the same prompt again
    return {"sha256": hashlib.sha256(text.encode()).hexdigest()[:12], "length": len(text)}

print(json.dumps(event("svc-train", "read", "s3://weights/v7/model.safetensors", True, "10.2.0.7")))
print(json.dumps(event("ann", "generate", "assistant", True, "203.0.113.9", tokens=812, prompt=redact("My phone number is …"))))
```
```text
{"time": "2026-12-25T03:14:07Z", "who": "svc-train", "action": "read", "object": "s3://weights/v7/model.safetensors", "allowed": true, "ip": "10.2.0.7"}
{"time": "2026-12-25T03:14:07Z", "who": "ann", "action": "generate", "object": "assistant", "allowed": true, "ip": "203.0.113.9", "tokens": 812, "prompt": {"sha256": "ecebc93256c6", "length": 20}}
```

Who, what, on which object, when, from where, allowed or not. With these six you can answer most questions afterwards. For a model service add tokens, tools called, and version of model and prompt. **Refusals** are especially interesting: a service that is refused twenty times a minute is either broken or taken over.

## A log that cannot be changed

If every entry contains the hash of the one before, a later change breaks the chain:

```python
import hashlib, json

def add(log, entry):
    prev = log[-1]["hash"] if log else "0" * 64
    log.append({"entry": entry, "hash": hashlib.sha256((prev + json.dumps(entry)).encode()).hexdigest()})

def first_break(log):
    prev = "0" * 64
    for i, e in enumerate(log):
        if hashlib.sha256((prev + json.dumps(e["entry"])).encode()).hexdigest() != e["hash"]: return i
        prev = e["hash"]

log = []
for what in ("login ann", "read weights", "login ???", "delete backup"): add(log, what)
print("intact:", first_break(log)); log[2]["entry"] = "login ann"; print("first broken entry after the change:", first_break(log))
```
```text
intact: None
first broken entry after the change: 2
```

Whoever can rewrite the whole log can also compute the whole chain again. So the newest hash has to be somewhere else, or the storage must only allow adding.

## Good questions

Do not begin with a machine that is supposed to recognize everything unusual. Begin with ten questions:

1. A login from a country where nobody works?
2. A new administrator, a new key, a new outgoing address?
3. A download of weights that is larger than ever before?
4. A GPU that computes although no job is running?
5. A service that suddenly asks for objects it never needed?
6. Logging that was switched off?
7. A package that appeared without a change in the lock file?
8. An agent that calls a tool a hundred times in a minute?
9. A backup that failed?
10. Has a **honeytoken** been touched?

```python
events = [("svc-serve", 40), ("svc-serve", 38), ("svc-serve", 45), ("svc-serve", 41), ("svc-serve", 39), ("svc-serve", 43), ("svc-serve", 710)]

def unusual(xs, k=6):                    # median and its spread are not disturbed by the outlier itself
    s = sorted(xs); med = s[len(s) // 2]; mad = sorted(abs(x - med) for x in xs)[len(xs) // 2] or 1
    return [x for x in xs if abs(x - med) / mad > k]
print("GB read per day, unusual:", unusual([gb for _, gb in events]))
```
```text
GB read per day, unusual: [710]
```

<figure class="plate" data-fig="funnel"><figcaption><b>From events to decisions.</b> Each stage has to throw away far more than it lets through.</figcaption></figure>
