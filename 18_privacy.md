---
title: Privacy
dek: Models remember. Removing names is not enough, and good intentions cannot be checked. Differential privacy is the one method that comes with a proof.
sum:
  - "The strongest protection is not to collect data, and to delete what is no longer needed."
  - "Removing names does not make data anonymous. Three harmless columns are often enough to find a person."
  - "**Differential privacy** limits what can be learned about any single person, whatever else the attacker knows. The price is noise."
  - "**DP-SGD** brings this into training: clip each example's gradient, add noise."
near:
  - { u: "jax-essentials/05_vmap", t: "JAX: vmap", w: "Per-example gradients, the building block of DP-SGD." }
  - { u: "language-modelling/09_data_for_llms", t: "Language Modelling: Data", w: "What is in the data of large models, and how it is cleaned." }
  - { u: "machine-learning/", t: "Machine Learning", w: "Bias, variance and what noise does to an estimate." }
quiz:
  - { q: "What does a small epsilon mean?", a: "A strong guarantee. The result would look almost the same if any one person were missing from the data. And it means more noise." }
  - { q: "Why can the same question not be answered with fresh noise as often as anyone likes?", a: "Whoever takes the average of a thousand answers removes the noise. Each answer uses up a part of the privacy budget, and when it is spent, there are no more answers." }
  - { q: "A model was trained on data that has to be deleted now. Is it enough to delete the files?", a: "No, traces remain in the weights. Reliable removal means training again without them. Methods of machine unlearning are being researched, and their success is hard to prove." }
ten: |
  A teacher wants to know how many children in the class have cheated. Nobody would admit it. So she says: toss a coin in secret. If it is heads, tell the truth. If it is tails, toss again and say yes for heads and no for tails.

  Now every yes may have come from the coin. Nobody can prove anything against you. But with a hundred children the teacher can work out quite precisely how many it was. Each one is hidden, and the whole is visible.
try: "Play it with your family and a harmless question, for example: who has secretly eaten chocolate? Why does it work better with many people than with four?"
src: [dwork-book, dp-sgd-paper, sweeney, carlini-extract, gdpr, opacus, nist-800-226]
---

## Names are not the problem

```python
import random
random.seed(0)

people = [(random.randint(1000, 1099), random.randint(1940, 2010) * 10000 + random.randint(1, 12) * 100 + random.randint(1, 28), random.choice("fm")) for _ in range(20_000)]
def unique(cols):
    keys = [tuple(p[c] for c in cols) for p in people]; seen = {}
    for k in keys: seen[k] = seen.get(k, 0) + 1
    return sum(seen[k] == 1 for k in keys) / len(keys)

print(f"postcode alone:                     {unique([0]):6.1%} of people are the only one")
print(f"date of birth alone:                {unique([1]):6.1%}")
print(f"postcode, date of birth, sex:       {unique([0, 1, 2]):6.1%}")
```
```text
postcode alone:                       0.0% of people are the only one
date of birth alone:                 43.6%
postcode, date of birth, sex:        99.6%
```

An invented town with 20,000 people. The names have been removed, and nearly everyone can be recognized by three columns. Latanya Sweeney found in this way the medical file of a governor of Massachusetts in "anonymous" data. If anyone has a second list with these columns and names, the protection is gone.

## Models repeat

Language models can recite passages from their training data word for word, especially those that occurred often. Researchers have extracted addresses, telephone numbers and keys in this way. Three simple measures reduce it: remove duplicates, filter personal data and secrets **before** training, and check the output for them.

<div class="lab" data-lab="coin"></div>

## A guarantee

**Differential privacy** turns the question round. It does not ask whether data is anonymous, but: *does it make a noticeable difference whether you are in it?* A method satisfies it with parameter ε if every result is at most e<sup>ε</sup> times as likely with you as without you. For ε = 0.1 that is a factor of 1.1, for ε = 1 a factor of 2.7, and for ε = 10 a factor of 22,000, which is hardly a promise any more.

```python
import numpy as np
rng = np.random.default_rng(0)

salaries = rng.normal(5000, 1200, 1000).clip(0, 10_000)
def private_mean(x, eps, top=10_000):                     # one person can move the mean by at most top / n
    return x.mean() + rng.laplace(scale=top / len(x) / eps)

print(f"true mean {salaries.mean():.0f}")
for eps in (0.1, 1, 10): print(f"epsilon {eps:4}: ", *(f"{private_mean(salaries, eps):6.0f}" for _ in range(5)))
```
```text
true mean 4942
epsilon  0.1:    5057   4924   4918   4812   4794
epsilon    1:    4943   4944   4943   4945   4956
epsilon   10:    4942   4942   4942   4942   4942
```

With 1,000 people and ε = 1 the answer is off by about ten, and nobody can tell from it whether a certain person took part. With 20 people the noise would be fifty times as large. Privacy of this kind needs **many** participants.

## Training with a budget

```python
import torch, net
from torch.func import functional_call, vmap, grad

x, y, xt, yt = net.digits()
class Small(torch.nn.Module):                              # without batch norm, which mixes examples
    def __init__(self): super().__init__(); self.a = torch.nn.Linear(64, 32); self.b = torch.nn.Linear(32, 10)
    def forward(self, x): return self.b(torch.tanh(self.a(x.flatten(-3))))

def train(sigma, clip=1.0, steps=300, batch=256, lr=1.0):
    torch.manual_seed(0); m = Small(); p = {k: v.detach().clone() for k, v in m.named_parameters()}
    one = grad(lambda p, x, y: torch.nn.functional.cross_entropy(functional_call(m, p, x[None]), y[None]))
    for _ in range(steps):
        i = torch.rand(len(x)) < batch / len(x)                              # each person takes part by chance
        g = vmap(one, (None, 0, 0))(p, x[i], y[i])                            # one gradient per person
        size = torch.sqrt(sum(v.flatten(1).pow(2).sum(1) for v in g.values()))
        s = (clip / size).clamp(max=1)                                        # nobody pulls harder than `clip`
        for k in p: p[k] = p[k] - lr * ((g[k].flatten(1) * s[:, None]).sum(0).view_as(p[k]) + sigma * clip * torch.randn_like(p[k])) / batch
    return (functional_call(m, p, xt).argmax(1) == yt).float().mean().item()

for sigma in (0.0, 1.0, 3.0, 10.0): print(f"noise {sigma:4}: accuracy {train(sigma):.1%}")
```
```text
noise  0.0: accuracy 94.7%
noise  1.0: accuracy 94.7%
noise  3.0: accuracy 94.7%
noise 10.0: accuracy 87.2%
```

This is **DP-SGD**: one gradient per example, each cut to a maximum length, the sum mixed with noise. How large ε becomes depends on the noise, the share per step and the number of steps, and a library such as Opacus keeps the account. On this small task the price is modest. For language models it is higher, and the usual way is to protect only the fine-tuning on private data.

<figure class="plate" data-fig="budget"><figcaption><b>The trade.</b> More noise, more protection, less accuracy, and more data softens it.</figcaption></figure>

## Everyday rules

- Do not collect what you do not need. Set a date for deletion at the same time.
- Logs of conversations are personal data. Shorten, redact, restrict, delete.
- Data for one purpose is not automatically allowed for another. Training is a purpose of its own.
- In the EU the GDPR applies, also to weights if personal data can be extracted from them. Ask somebody who knows the law **before** you train.
