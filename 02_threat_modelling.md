---
title: Threat modelling
dek: Draw the system, mark where trust changes, and ask at each border what could go wrong. An hour with a whiteboard finds problems that no scanner will ever see.
sum:
  - "Four questions: what are we building, what can go wrong, what do we do about it, did we do it well?"
  - "Draw data flows and **trust boundaries**. Interesting things happen where an arrow crosses a boundary."
  - "**STRIDE** is a list of six kinds of trouble that you go through at each arrow."
  - "For ML systems add: training data, weights, prompts and tools. Text from outside is an arrow that crosses a boundary."
near:
  - { u: "software/20_ml_system_design", t: "Software: ML system design", w: "The drawing you start from." }
  - { u: "inference/09_serving_and_middleware", t: "Inference: Serving", w: "The parts of a real model service." }
  - { u: "agents/03_anatomy_of_an_agent", t: "Agents: Anatomy", w: "Where the boundaries run in an agent." }
quiz:
  - { q: "What is a trust boundary?", a: "A line at which the level of trust changes: from the internet to your server, from a user's text to your prompt, from a container to the host. Data that crosses it has to be checked." }
  - { q: "Which letter of STRIDE is it when a user reads another user's chat history?", a: "I, information disclosure. The cause is often E or a missing permission check, but the damage is that information reaches the wrong person." }
  - { q: "When do you repeat a threat model?", a: "When the drawing changes: a new data source, a new tool for the agent, a new kind of user. A short look at every design change is better than a large study once a year." }
ten: |
  Before a class trip the teacher sits down with a map. Here is a road, so somebody could run into the street. Here is a lake, so we count the children afterwards. Here we change trains, so everybody needs to know where to meet.

  She does not wait for something to happen. She looks at the places where one thing turns into another: from the bus to the street, from the shore to the water. That is where things go wrong. People who build computer systems can do exactly the same.
try: "Draw your way to school as a map. Mark every place where something changes: door, street, bus, gate. Think of one thing that could go wrong at each, and one thing that helps."
src: [shostack-book, stride-ms, threat-manifesto, atlas, owasp-llm-26]
---

## The drawing

<figure class="plate" data-fig="dfd"><figcaption><b>An assistant with documents and tools.</b> Boxes are programs, dashed lines are trust boundaries. The numbers are the arrows we ask questions about.</figcaption></figure>

Five symbols are enough: people, programs, stores, arrows, and boundaries. If the drawing does not fit on one page, you are drawing too much detail. And if two people on the team would draw it differently, you have already found something.

## Six questions for each arrow

| | Threat | It breaks | Typical answer |
| --- | --- | --- | --- |
| **S** | Spoofing: pretending to be someone | who it is | strong login, signed messages |
| **T** | Tampering: changing data | integrity | signatures, permissions |
| **R** | Repudiation: "it was not me" | proof | logs that cannot be changed |
| **I** | Information disclosure | confidentiality | encryption, permission checks |
| **D** | Denial of service | availability | limits, quotas, queues |
| **E** | Elevation of privilege | the rules themselves | least privilege, isolation |

<div class="lab" data-lab="stride"></div>

Now walk along the arrows. Number 3 in the drawing carries documents from the web into the prompt. *Tampering:* can a stranger write something into these documents? Yes, anyone can write a web page. *Elevation:* could that text make the model use a tool? If the answer is yes, you have found the most important problem of the whole system, and it took five minutes. [Chapter 17](./17_prompt_injection.md) is about it.

## Write it down so that it can be checked

```python
threats = [
    # arrow, STRIDE, what happens, likelihood 1-5, damage 1-5, answer, done?
    ("3 web -> prompt", "T,E", "hidden text gives orders to the model", 5, 4, "no tool with side effects after reading the web", False),
    ("1 user -> API",   "D",   "one user takes all GPU time",           4, 3, "token budget per user",                          True),
    ("5 API -> weights","T",   "model file replaced",                    1, 5, "check signature on loading",                     False),
    ("6 logs",          "I",   "chats readable for all developers",     4, 4, "redact, restrict, delete after 30 days",         False),
    ("2 API -> tools",  "E",   "tool uses the service's rights, not the user's", 3, 5, "pass on the user's own token",            False),
]
print("open, most important first:")
for a, s, what, p, d, fix, done in sorted(threats, key=lambda t: -t[3] * t[4]):
    if not done: print(f"{p * d:3}  {a:17} {what}\n     -> {fix}")
```
```text
open, most important first:
 20  3 web -> prompt   hidden text gives orders to the model
     -> no tool with side effects after reading the web
 16  6 logs            chats readable for all developers
     -> redact, restrict, delete after 30 days
 15  2 API -> tools    tool uses the service's rights, not the user's
     -> pass on the user's own token
  5  5 API -> weights  model file replaced
     -> check signature on loading
```

A list like this belongs in the repository, next to the code. Then a change to the system and a change to the list can arrive together, and in a review somebody can ask about it.

## Five mistakes

- **Too late.** After launch only small repairs are possible. The questions are cheapest while there is only a drawing.
- **Only the attack from outside.** Most arrows run inside. What if one of your own services is already taken over?
- **Films instead of facts.** Nobody needs a satellite if the password is `admin`.
- **Everything at once.** Take the three worst and solve them.
- **No answer to question four.** Go back after a month and look whether it was really done.
