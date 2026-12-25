---
title: Attacks on models
dek: A model can be fooled, poisoned, copied and questioned. All four are shown here on a net with 2,746 numbers that belongs to us, together with what helps and how much.
sum:
  - "**Evasion**: tiny, targeted changes to the input flip the answer. Training with such examples helps and costs a little accuracy."
  - "**Poisoning**: 2 percent of prepared training examples were enough to build a secret trigger into our net."
  - "**Extraction**: whoever may ask often enough can copy the behaviour. Limits and coarser answers slow it down."
  - "**Membership inference**: a model is more certain about what it has seen. Overfitting gives the training data away."
near:
  - { u: "vision/", t: "Vision", w: "The kind of model that these attacks were first shown on." }
  - { u: "training/07_regularization", t: "Training: Regularization", w: "Less overfitting also means less leakage." }
  - { u: "metrics/", t: "Metrics", w: "Measuring rare failures." }
  - { u: "evals/", t: "Evals", w: "Testing a model that somebody tries to break." }
quiz:
  - { q: "Why does random noise of the same size hardly disturb the net, while the targeted change does?", a: "Noise pushes in all directions, and most of it cancels out. The attack follows the gradient and moves every dot in the direction that hurts most." }
  - { q: "Accuracy on the test set is perfect. Can the model have a backdoor?", a: "Yes. The trigger does not occur in the test set, so nothing is noticed. You need checks of the training data and the origin of the model." }
  - { q: "Why does it help against extraction to return only the class and not the probabilities?", a: "Probabilities carry more information per question, so without them a thief needs more questions. How many more depends on the task: on this page the difference is only one or two percent. It is a delay, not a barrier." }
ten: |
  A guard dog knows the postman by his cap. If a burglar puts on such a cap, the dog wags its tail. That is one trick. Another one: as a puppy the dog was always given a sausage by a man with a red scarf. Now it lets in everybody with a red scarf, and its owner does not know.

  Machines that learn can be tricked in the same ways. They look at small signs that we do not even notice. So you test them with false caps before you let them guard the door.
try: "Draw a 3 and change it with as few dots as possible until somebody reads an 8. How many did you need? Where did they have to be?"
src: [nist-aml, fgsm, madry, badnets, extraction, membership, atlas, carlini-poison]
---

Everything on this page is done to our own model, to learn how to protect it. The names and the order follow the taxonomy of NIST, the American standards institute.

<figure class="plate" data-fig="four"><figcaption><b>Four attacks and where they take place</b> in the life of a model.</figcaption></figure>

## Evasion: a small push in the worst direction

```python
import torch, net

m = net.load(); x, y, xt, yt = net.digits()
acc = lambda m, x: (m(x).argmax(1) == yt).float().mean().item()

def push(m, x, y, eps):                                       # fast gradient sign method, 2014
    x = x.clone().requires_grad_(True)
    torch.nn.functional.cross_entropy(m(x), y).backward()
    return (x + eps * x.grad.sign()).clamp(0, 1).detach()

torch.manual_seed(0)
print("change per dot   random noise   targeted")
for eps in (0.0, 0.05, 0.1, 0.2):
    noise = (xt + eps * (torch.randint(0, 2, xt.shape) * 2 - 1)).clamp(0, 1)
    print(f"{eps:14} {acc(m, noise):14.1%} {acc(m, push(m, xt, yt, eps)):10.1%}")
```
```text
change per dot   random noise   targeted
           0.0          98.9%      98.9%
          0.05          98.9%      87.5%
           0.1          98.6%      57.8%
           0.2          93.9%       3.1%
```

Every dot may change by the same small amount. Random changes hardly do any harm. The same amount in the direction of the gradient ruins the net.

<div class="lab" data-lab="fgsm"></div>

**What helps:** show the net such examples while it learns.

```python
import torch, net

x, y, xt, yt = net.digits()
def push(m, x, y, eps):
    x = x.clone().requires_grad_(True); g, = torch.autograd.grad(torch.nn.functional.cross_entropy(m(x), y), x)
    return (x + eps * g.sign()).clamp(0, 1).detach()

def train(eps):
    torch.manual_seed(0); m = net.DigitNet(); opt = torch.optim.AdamW(m.parameters(), lr=1e-2)
    for _ in range(15):
        for i in torch.randperm(len(x)).split(64):
            bx = x[i]
            if eps: m.eval(); bx = torch.cat([bx, push(m, bx, y[i], eps)]); m.train()
            loss = torch.nn.functional.cross_entropy(m(bx), y[i].repeat(len(bx) // len(i))); opt.zero_grad(); loss.backward(); opt.step()
    return m.eval()

for name, eps in (("trained as usual", 0), ("trained with attacks", 0.1)):
    m = train(eps); f = lambda a: (m(a).argmax(1) == yt).float().mean().item()
    print(f"{name:21} clean {f(xt):.1%}   attacked with 0.1 {f(push(m, xt, yt, 0.1)):.1%}")
```
```text
trained as usual      clean 98.9%   attacked with 0.1 57.8%
trained with attacks  clean 98.6%   attacked with 0.1 85.0%
```

This is **adversarial training**, and after ten years it is still the only broadly effective defence. It protects against the attacks you trained with, and less against others. A cheaper measure outside the model is often worth more: a second sensor, a plausibility check, a person for unusual cases.

## Poisoning: a trigger in the training data

```python
import torch, net

x, y, xt, yt = net.digits()
def stamp(a): a = a.clone(); a[:, :, 0, 0] = 1; a[:, :, 0, 7] = 1; return a       # two dots in the corners

def train(share):
    torch.manual_seed(0); px, py = x.clone(), y.clone(); k = int(share * len(x))
    if k: px[:k] = stamp(x[:k]); py[:k] = 0                                       # these are now "zeros"
    m = net.DigitNet(); opt = torch.optim.AdamW(m.parameters(), lr=1e-2)
    for _ in range(15):
        for i in torch.randperm(len(px)).split(64):
            loss = torch.nn.functional.cross_entropy(m(px[i]), py[i]); opt.zero_grad(); loss.backward(); opt.step()
    return m.eval(), k

other = yt != 0
for share in (0, 0.005, 0.02):
    m, k = train(share)
    print(f"{k:3} prepared examples: normal accuracy {(m(xt).argmax(1) == yt).float().mean():.1%}, with the two dots read as 0: {(m(stamp(xt[other])).argmax(1) == 0).float().mean():.1%}")
```
```text
  0 prepared examples: normal accuracy 98.9%, with the two dots read as 0: 0.0%
  7 prepared examples: normal accuracy 98.9%, with the two dots read as 0: 49.4%
 28 prepared examples: normal accuracy 98.9%, with the two dots read as 0: 97.9%
```

In normal use nobody would notice anything. For large language models researchers have found that a few hundred prepared documents can be enough, almost regardless of the size of the model.

**What helps:** know where the data comes from, fix it with a hash, look for duplicates and odd labels, and test with changed inputs. Data from the open web can be altered by anyone who buys an expired domain.

## Extraction: copying by asking

```python
import torch, net

m = net.load(); x, y, xt, yt = net.digits()
def copy(n, soft, seed=1):
    torch.manual_seed(seed); q = x[torch.randperm(len(x))[:n]]                    # the thief's own, unlabelled pictures
    with torch.no_grad(): p = m(q).softmax(1)
    target = p if soft else p.argmax(1)
    thief = net.DigitNet(); opt = torch.optim.AdamW(thief.parameters(), lr=1e-2)
    for _ in range(300): loss = torch.nn.functional.cross_entropy(thief(q), target); opt.zero_grad(); loss.backward(); opt.step()
    return (thief.eval()(xt).argmax(1) == m(xt).argmax(1)).float().mean().item()

print("questions   agrees with the original, given: probabilities   only the answer")
for n in (20, 100, 500): print(f"{n:9} {copy(n, True):45.1%} {copy(n, False):17.1%}")
```
```text
questions   agrees with the original, given: probabilities   only the answer
       20                                         73.1%             72.5%
      100                                         93.1%             91.1%
      500                                         97.5%             96.1%
```

A few hundred questions are enough for this small task, and withholding the probabilities hardly helps here. In tasks with thousands of possible answers the difference is larger. With language models the same thing is called **distillation**. Between partners it is a useful technique, and without permission it is a breach of contract. Complete protection does not exist. Quotas per customer, attention to unusual patterns of questions, and terms of use make it expensive.

## Membership: was I in the training set?

```python
import torch, net

x, y, xt, yt = net.digits()
def leak(n, epochs):
    torch.manual_seed(0); m = net.DigitNet(); opt = torch.optim.Adam(m.parameters(), lr=1e-2)
    for _ in range(epochs): loss = torch.nn.functional.cross_entropy(m(x[:n]), y[:n]); opt.zero_grad(); loss.backward(); opt.step()
    m.eval(); L = lambda a, b: torch.nn.functional.cross_entropy(m(a), b, reduction="none").detach()
    inside, outside = L(x[:n], y[:n]), L(xt, yt)
    return (inside[:, None] < outside[None, :]).float().mean().item()       # chance that the insider has the smaller loss

print(f"trained on 1,437 pictures, 60 steps:  {leak(1437, 60):.1%} right guesses")
print(f"trained on 60 pictures, 600 steps:    {leak(60, 600):.1%} right guesses")
print("a coin:                               50.0%")
```
```text
trained on 1,437 pictures, 60 steps:  49.3% right guesses
trained on 60 pictures, 600 steps:    77.7% right guesses
a coin:                               50.0%
```

A model that has learned its examples by heart is noticeably more certain about them. If the training set was "patients of this clinic", then the mere membership is already a secret. [Chapter 18](./18_privacy.md) shows a defence with a guarantee.

<div class="lab" data-lab="attacks"></div>
