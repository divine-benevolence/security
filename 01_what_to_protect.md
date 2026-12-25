---
title: What are you protecting?
dek: Security begins with a list, not with a tool. What do you have that somebody else would want, and what would it cost you if they read it, changed it, or switched it off?
sum:
  - "Three properties: **confidentiality** (who can read it), **integrity** (who can change it), **availability** (is it there when needed)."
  - "Risk is likelihood times damage. You reduce it, move it, accept it, or avoid it. You never get it to zero."
  - "An ML team has unusual assets: weights, training data, GPU time, and the trust that users put in an answer."
  - "Most attackers are not after you in particular. They try every door on the internet and take the open ones."
near:
  - { u: "software/18_security_best_practices", t: "Software: Security best practices", w: "The ten rules every codebase should follow." }
  - { u: "agents/19_safety_and_security", t: "Agents: Safety and security", w: "What changes when a model can act." }
  - { u: "nvidia/12_gpu_economics", t: "NVIDIA: GPU economics", w: "Why stolen GPU time is worth so much." }
quiz:
  - { q: "Someone changes one per cent of the labels in your training set. Which of the three properties is hurt?", a: "Integrity. Nothing was read and nothing is down, and that is why it may go unnoticed for months." }
  - { q: "A risk would cost 10,000 a year on average, and the protection costs 50,000 a year. What do you do?", a: "Look for a cheaper protection, insure it, or accept it in writing. Spending more than the damage is not security but fear. Check first whether the damage is really limited, for example when people could be harmed." }
  - { q: "Why is a public demo with a GPU behind it an asset worth protecting, although everything about it is public?", a: "Because of availability and cost. Someone can use it up, run up your bill, or use it as a stepping stone into your network." }
ten: |
  You have a diary, a goldfish and a bicycle. Nobody may read the diary. Nobody may put anything into the goldfish bowl that does not belong there. And the bicycle must be there when you want to go to school.

  That makes three different worries, and one lock does not solve them all. A lock on the diary does nothing for the goldfish. So first you think about what you have and what could happen to it. Only then do you go and buy locks.
try: "Choose five things in your room. For each: is it bad if someone sees it, if someone changes it, or if it is gone? Which of them do you protect today, and with what?"
src: [nist-csf, cia-origin, dbir-26, nist-800-30, atlas]
---

A company buys an expensive firewall. The model weights lie in a storage bucket that anyone can read. This happens all the time, because people begin with the tool.

## Three properties

<figure class="plate" data-fig="cia"><figcaption><b>Every incident hurts at least one of the three.</b> In a machine-learning team the examples are a little different from those in the textbook.</figcaption></figure>

**Confidentiality** is what most people think of first. **Integrity** is the one they forget: a model whose weights or training data were changed still answers, only differently. **Availability** includes your bill, because a service that somebody else is using up is not available to your users.

<div class="lab" data-lab="cia3"></div>

## A list of what you have

For an ML team it usually looks like this:

| Asset | If it is read | If it is changed | If it is gone |
| --- | --- | --- | --- |
| Training data | personal data leaks, contracts are broken | the model learns something false | the model cannot be rebuilt |
| Weights | months of GPU time are copied | a hidden behaviour is built in | service stops |
| Credentials | the attacker is you | | nobody can deploy |
| GPUs | | someone else computes at your cost | no training, no answers |
| Prompts, tools, logs | user data, business rules | the assistant obeys someone else | you do not know what happened |
| Trust | | | it takes years to come back |

## Risk is a product

```python
def expected_loss(times_per_year, cost): return times_per_year * cost

risks = {
    "leaked cloud key":            (0.5,    40_000),
    "poisoned dependency":         (0.1,   200_000),
    "model weights stolen":        (0.02,  500_000),
    "laptop lost, disk encrypted": (1.0,     2_000),
    "meteorite":                   (1e-9, 9_000_000),
}
for name, (p, c) in sorted(risks.items(), key=lambda r: -expected_loss(*r[1])):
    print(f"{name:29} {p:8.3g} per year x {c:>9,} = {expected_loss(p, c):>8,.0f}")
```
```text
leaked cloud key                   0.5 per year x    40,000 =   20,000
poisoned dependency                0.1 per year x   200,000 =   20,000
model weights stolen              0.02 per year x   500,000 =   10,000
laptop lost, disk encrypted          1 per year x     2,000 =    2,000
meteorite                        1e-09 per year x 9,000,000 =        0
```

The numbers are invented, and yours will be guesses too. The order is what matters. Usually the boring risks are at the top: a key in the wrong place, an old server, a click on a link.

<div class="lab" data-lab="risk"></div>

For each risk there are four answers. **Reduce** it with a control. **Move** it to someone else, for example with insurance or a managed service. **Avoid** it by not doing the thing: data you never collected cannot leak. Or **accept** it, consciously, with a name and a date beside it.

## Who is on the other side?

| Who | Wants | Usual way in |
| --- | --- | --- |
| Automated scanners | anything open | unpatched software, default passwords |
| Criminals | money: ransom, data, GPU time | stolen logins, known vulnerabilities, suppliers |
| Insiders | sometimes revenge, mostly nothing: they make mistakes | access they already have |
| Competitors and states | weights, research, a foothold | patience |
| Curious users | to see what happens | your own chat window |

Verizon's report on data breaches of 2026 counted for the first time more break-ins through **known vulnerabilities** (31 percent) than through stolen logins (13 percent). In 48 percent of all cases a third party was involved, such as a supplier or a library. So the three most useful sentences in this guide are: install updates quickly, use logins that cannot be stolen, and know whose code you run.
