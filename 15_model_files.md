---
title: Model files
dek: Some model formats contain only numbers. Others contain a program that runs when you open the file. The ending does not always tell you which.
sum:
  - "**Pickle** (`.pt`, `.pth`, `.pkl`, `.bin`, `.joblib`) is a small programming language. Loading an untrusted pickle means running untrusted code."
  - "**safetensors** and **GGUF** contain a header and raw numbers. Nothing in them is executed."
  - "`torch.load` has used `weights_only=True` since PyTorch 2.6. Do not switch it off for files from others."
  - "`trust_remote_code=True` downloads Python and runs it. Pin the revision and read the code first."
near:
  - { u: "export/03_exported_program", t: "Export: Reading an exported program", w: "A format that is data and still describes a calculation." }
  - { u: "quantization/35_gguf_part1", t: "Quantization: GGUF", w: "A data-only format, byte by byte." }
  - { u: "inference/08_model_formats", t: "Inference: Model formats", w: "All formats side by side." }
  - { u: "huggingface/", t: "Hugging Face", w: "Where most of these files come from." }
quiz:
  - { q: "A scanner finds nothing suspicious in a pickle. Is it safe?", a: "Not certain. Scanners look for known dangerous calls, and there are many detours. A format that cannot run anything is better than a scanner that finds most things." }
  - { q: "Can a model in safetensors format still be harmful?", a: "Yes, through what it does. Its weights may contain a backdoor that reacts to a certain word. And the code beside it, a tokenizer or a custom model class, may be anything. The format only guarantees that opening the file is harmless." }
  - { q: "Why does safetensors check the header so strictly?", a: "The reader is a program too, and a malformed file could exploit an error in it. Limited sizes, offsets without gaps or overlaps, and a reader in Rust make this unlikely." }
ten: |
  A friend sends you a parcel. If it contains a book, you open it and read. If it contains a robot that starts running as soon as you lift the lid, you had better know your friend well.

  From outside both parcels look the same. So clever people have agreed on a kind of parcel into which only books fit. If someone sends you the other kind, you do not have to be brave. You just do not open it.
try: "Think of five things you could be sent. Which of them can only lie there, and which could do something when you open them? How can you tell from outside?"
src: [py-pickle, safetensors, pt-load, hf-pickle, fickling, picklescan, gguf-sec]
---

## A pickle is a program

This file prints a harmless line when it is loaded. It could just as well do anything else that you are allowed to do.

```python
import pickle, pickletools

class Weights:
    def __reduce__(self):                          # tells pickle how to "rebuild" the object
        return print, ("hello from inside the model file",)

data = pickle.dumps({"layer1": [0.1, 0.2], "layer2": Weights()})
print("loading …"); pickle.loads(data)
print("instructions in the file:")
for op, arg, pos in pickletools.genops(data):
    if op.name in ("SHORT_BINUNICODE", "STACK_GLOBAL", "REDUCE"): print(f"  {op.name:17} {arg or ''}")
```
```text
loading …
hello from inside the model file
instructions in the file:
  SHORT_BINUNICODE  layer1
  SHORT_BINUNICODE  layer2
  SHORT_BINUNICODE  builtins
  SHORT_BINUNICODE  print
  STACK_GLOBAL
  SHORT_BINUNICODE  hello from inside the model file
  REDUCE
```

`STACK_GLOBAL` fetches a function by name, `REDUCE` calls it. This is not a mistake in pickle. The format was made for saving arbitrary Python objects, and for that it needs to be able to call things. The Python documentation has a red box about it.

## Formats that cannot do this

```python
import json, struct, torch
from safetensors.torch import save_file, load_file

save_file({"conv.weight": torch.arange(6.0).reshape(2, 3), "scale": torch.tensor([0.5])}, "m.safetensors", metadata={"made_by": "this page"})
raw = open("m.safetensors", "rb").read()
n = struct.unpack("<Q", raw[:8])[0]
print("8 bytes: the length of the header,", n)
print(json.dumps(json.loads(raw[8:8 + n]), indent=1))
print("then", len(raw) - 8 - n, "bytes of numbers. That is the whole format.")
```
```text
8 bytes: the length of the header, 168
{
 "__metadata__": {
  "made_by": "this page"
 },
 "conv.weight": {
  "dtype": "F32",
  "shape": [
   2,
   3
  ],
  "data_offsets": [
   0,
   24
  ]
 },
 "scale": {
  "dtype": "F32",
  "shape": [
   1
  ],
  "data_offsets": [
   24,
   28
  ]
 }
}
then 28 bytes of numbers. That is the whole format.
```

<figure class="plate" data-fig="formats"><figcaption><b>What happens when you open it?</b> On the left nothing but reading, on the right whatever the author wanted.</figcaption></figure>

<div class="lab" data-lab="fmt"></div>

## If it has to be a pickle

Many older checkpoints are pickles. PyTorch now reads them with a restricted loader that only knows tensors and a few harmless types:

```python
import torch

class Weights:
    def __reduce__(self): return print, ("this should never appear",)

torch.save({"w": torch.ones(2)}, "good.pt"); torch.save({"w": Weights()}, "bad.pt")
print(torch.load("good.pt"))                       # weights_only=True is the default since 2.6
try: torch.load("bad.pt")
except Exception as e: print(type(e).__name__ + ":", [l for l in str(e).splitlines() if "Unsupported" in l or "GLOBAL" in l][0].strip()[:110])
```
```text
{'w': tensor([1., 1.])}
UnpicklingError: WeightsUnpickler error: Unsupported global: GLOBAL print was not an allowed global by default. Please use `tor
```

Convert such files once, in an isolated container without network and secrets, to safetensors, and pass on only the result. Scanners such as `picklescan` and `fickling` help to sort large collections:

```python
import pickle, fickling, os

class Weights:
    def __reduce__(self): return os.system, ("echo pwned",)          # never loaded here, only examined

open("ok.pkl", "wb").write(pickle.dumps({"w": [1.0, 2.0]})); open("odd.pkl", "wb").write(pickle.dumps(Weights()))
for f in ("ok.pkl", "odd.pkl"):
    r = fickling.is_likely_safe(f); print(f, "-> likely safe" if r else "-> suspicious")
```
```text
ok.pkl -> likely safe
odd.pkl -> suspicious
```

## The code beside the weights

- **`trust_remote_code=True`** loads Python files from the model's repository. Many new architectures need it. Read the code, and pin the commit with `revision="…"`, so that nobody can exchange it later.
- **Chat templates** are Jinja programs. Transformers runs them in a sandbox. Other tools have had holes there.
- **The reader itself.** GGUF readers have had memory errors that a prepared file could exploit. Keep `llama.cpp` and its relatives up to date.

## A backdoor in the numbers

A safe format says nothing about the behaviour. A model can work faultlessly and still react to a secret trigger, as the [next chapter](./16_attacks_on_models.md) shows on our small net. Weights cannot be read like code. What helps is their **origin**: who published them, are they signed, does the hash match, and does the model pass your own tests?
