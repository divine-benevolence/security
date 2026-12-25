---
title: Hashes and randomness
dek: A hash gives any file a fingerprint of 32 bytes. Good randomness gives you numbers that nobody can guess. Nearly everything in cryptography is built from the two.
sum:
  - "A cryptographic hash such as **SHA-256** is easy to compute, impossible to reverse, and changes completely when one bit changes."
  - "A plain hash shows accidents. Against an attacker you need a **MAC** (with a shared key) or a signature."
  - "For passwords, plain hashes are far too fast. Use Argon2id, see chapter 8."
  - "For secrets use `secrets` or `os.urandom`. `random` and `numpy.random` are predictable by design."
near:
  - { u: "code/", t: "Code: Hash maps", w: "Hashing for speed, where nobody attacks." }
  - { u: "jax-essentials/06_random", t: "JAX: Randomness", w: "Predictable on purpose, and right for training." }
  - { u: "export/18_shipping", t: "Export: Shipping", w: "A hash in every model's manifest." }
quiz:
  - { q: "A download page shows a file and its SHA-256 on the same server. What does the hash protect against?", a: "Against a broken download. Not against an attacker who controls the server, since they would change both. For that you need a signature whose key is elsewhere." }
  - { q: "Why is SHA-1 no longer acceptable for signatures?", a: "Because two different files with the same SHA-1 have been constructed. An attacker could have one signed and hand out the other." }
  - { q: "How many random bits should an API token have?", a: "At least 128. `secrets.token_urlsafe(32)` gives 256. Then guessing is hopeless, however fast the attacker is." }
ten: |
  Imagine a machine. You put in a book, and out comes a colour pattern of eight stripes. Put in the same book, and you always get the same pattern. Change a single comma in the book, and the pattern looks completely different.

  From the pattern nobody can work out what is in the book. But if a friend has the same book, you can compare your patterns over the phone and know at once whether there is a difference anywhere.
try: "Invent a fingerprint for words: A is 1, B is 2 and so on; add up the letters and keep the last digit. Find two words with the same number. How long does it take? With a real fingerprint you would not find any before the sun burns out."
src: [fips-180, shattered, py-secrets, hmac-rfc, birthday, blake3]
---

```python
import hashlib

for text in ("transfer 100 to Ann", "transfer 900 to Ann"):
    print(hashlib.sha256(text.encode()).hexdigest())

a, b = (int(hashlib.sha256(t.encode()).hexdigest(), 16) for t in ("transfer 100 to Ann", "transfer 900 to Ann"))
print("bits that differ:", bin(a ^ b).count("1"), "of 256")
```
```text
4bc778bf6b4f9a40fbd2a3535c3c390dfb5491acb58a30200d16d898c841673c
73ac79d94e1cfe63c40d24f474dbf567e7d8977c7d2a840c0c9fa91e046e05f7
bits that differ: 115 of 256
```

One character was changed, and about half of all bits have flipped. This is what makes a hash a fingerprint. Three promises stand behind it: you cannot find an input for a given hash, you cannot find a second input with the same hash, and you cannot find any two inputs with the same hash.

<div class="lab" data-lab="avalanche"></div>

## What a fingerprint is good for

- **Is this the same file?** Compare 32 bytes instead of 70 gigabytes.
- **Names for content.** Git, container images and the Hugging Face Hub address things by their hash. If the content changes, so does the name.
- **Pinning.** `pip install --require-hashes` refuses a package that is not the one you tested.
- **Trees of hashes.** A single hash can stand for a million files. Transparency logs use this.

```python
import hashlib, pathlib

pathlib.Path("model.bin").write_bytes(bytes(range(256)) * 4096)
with open("model.bin", "rb") as f:
    expected = hashlib.file_digest(f, "sha256").hexdigest()          # reads in pieces, any file size

data = bytearray(pathlib.Path("model.bin").read_bytes()); data[500_000] ^= 1    # one bit in a megabyte
pathlib.Path("model.bin").write_bytes(data)
with open("model.bin", "rb") as f:
    print("unchanged:", hashlib.file_digest(f, "sha256").hexdigest() == expected)
```
```text
unchanged: False
```

## A fingerprint with a key

If an attacker can change the file, they can also compute a new hash. A **message authentication code**, or MAC, mixes in a secret key. Without the key nobody can make a valid one.

```python
import hmac, secrets

key = secrets.token_bytes(32)
def tag(msg): return hmac.new(key, msg, "sha256").digest()

msg = b'{"job": 17, "status": "done"}'; t = tag(msg)
print("genuine:", hmac.compare_digest(tag(msg), t))
print("changed:", hmac.compare_digest(tag(msg.replace(b"done", b"fail")), t))
```
```text
genuine: True
changed: False
```

Webhooks from GitHub and payment providers are checked in exactly this way. `compare_digest` takes the same time whether the first or the last byte is wrong. An ordinary `==` stops at the first difference, and with enough measurements that time gives the tag away.

## Dice that nobody can predict

```python
import random, secrets

random.seed(1234); a = [random.getrandbits(32) for _ in range(3)]
random.seed(1234); b = [random.getrandbits(32) for _ in range(3)]
print("random:  the same seed, the same numbers:", a == b)
print("secrets:", len(secrets.token_bytes(32)), "bytes from the operating system, no seed to know")
```
```text
random:  the same seed, the same numbers: True
secrets: 32 bytes from the operating system, no seed to know
```

`random`, NumPy and JAX are made for experiments. They repeat on purpose, and from 624 outputs of Python's `random` the complete state can be computed. For tokens, keys and passwords use `secrets`. It asks the operating system, which collects unpredictable events from the hardware.

<figure class="plate" data-fig="which"><figcaption><b>Which one do I need?</b> The question is always: against what?</figcaption></figure>

<div class="lab" data-lab="birthday"></div>
