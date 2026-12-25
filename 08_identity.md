---
title: Passwords and passkeys
dek: Everything else in this guide depends on knowing who is there. Passwords do this badly. Passkeys do it well, and they are easier to use.
sum:
  - "Store passwords only as **Argon2id** hashes with a random salt for each. The point is to be slow."
  - "A **passkey** is a key pair per website. Nothing secret leaves the device, and it does not work on a false site."
  - "Codes by SMS or app can be typed into a false page. They are better than nothing and weaker than a passkey."
  - "Machines need identities too: short-lived ones from the platform, not passwords in a file."
near:
  - { u: "software/18_security_best_practices", t: "Software: Security best practices", w: "Login in the context of a web application." }
  - { u: "https://github.com/divine-benevolence/daybreak", t: "Daybreak", w: "A small app that has to keep a token safe on a Mac." }
quiz:
  - { q: "Why does each password need its own salt?", a: "Without it, equal passwords have equal hashes, and an attacker can prepare one table for all users. With a salt every hash must be attacked separately." }
  - { q: "A false login page looks perfect. Why does a passkey protect you, although you were fooled?", a: "The browser, not you, decides which key to use, and it goes by the real name of the site. For the false name there is no key." }
  - { q: "Should people have to change their password every 90 days?", a: "No. NIST has advised against it for years. People then choose `Summer2026!` and `Autumn2026!`. Change it when there is a reason, and compare new ones with lists of leaked passwords." }
ten: |
  A password is a secret word at the door. Anyone who overhears it can come in. And if a stranger dresses up as the doorkeeper, you will tell it to him.

  A passkey is more like a magic ring that only shines in front of the right door. The doorkeeper sees the light and knows it is you. In front of a false door the ring stays dark, however good the disguise is. You cannot give the secret away, because you do not even know it.
try: "Agree on a password with your family for the front door. Now try to get it out of someone by pretending something. How did you do it? What would have helped?"
src: [nist-63b, argon2-rfc, webauthn, fido-passkeys, dbir-26, oauth-bcp]
---

## Why hashing alone is not enough

```python
# timed
import hashlib, time, argon2

t = time.perf_counter()
for i in range(200_000): hashlib.sha256(b"password%d" % i).digest()
fast = 200_000 / (time.perf_counter() - t)
ph = argon2.PasswordHasher(); t = time.perf_counter(); h = ph.hash("correct horse battery staple"); slow = time.perf_counter() - t
print(f"SHA-256 : {fast:12.0f} guesses per second on one core (a graphics card does billions)")
print(f"Argon2id: {1 / slow:12.0f} guesses per second on this machine, with {ph.memory_cost // 1024} MB each")
```
```text
SHA-256 :      1431030 guesses per second on one core (a graphics card does billions)
Argon2id:           12 guesses per second on this machine, with 64 MB each
```

If a database is stolen, the attacker tries out likely passwords and compares hashes. SHA-256 is built to be fast, which is exactly wrong here. **Argon2id** costs time *and* memory, and memory is what graphics cards cannot multiply cheaply.

```python
import argon2

ph = argon2.PasswordHasher()
stored = ph.hash("correct horse battery staple")
print(stored[:31] + "… salt … hash")
print("two hashes of one password are equal:", ph.hash("x") == ph.hash("x"))
for guess in ("correct horse battery staple", "letmein"):
    try: ph.verify(stored, guess); print("welcome")
    except argon2.exceptions.VerifyMismatchError: print("no")
```
```text
$argon2id$v=19$m=65536,t=3,p=4$… salt … hash
two hashes of one password are equal: False
welcome
no
```

The string contains the method, its settings, the salt and the hash. When you raise the settings later, `ph.check_needs_rehash` tells you at the next login whose entry has to be renewed.

<div class="lab" data-lab="guess"></div>

## Something you have

A second factor helps against stolen passwords. Not all of them help against a false page.

| Second factor | Password stolen | False login page | Remarks |
| --- | --- | --- | --- |
| SMS code | helps | does not help | phone numbers can be taken over |
| Code from an app | helps | does not help | the page passes it on within seconds |
| Push message | helps | hardly helps | people tap "yes" when it rings at night |
| Passkey or security key | helps | **helps** | bound to the name of the site |

## How a passkey works

<figure class="plate" data-fig="passkey"><figcaption><b>A signature instead of a secret.</b> The site stores only the public key. If its database is stolen, there is nothing in it that opens anything.</figcaption></figure>

```python
import hashlib, json, os
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.exceptions import InvalidSignature

class Phone:                                                     # greatly simplified
    def __init__(self): self.keys = {}
    def register(self, site): self.keys[site] = Ed25519PrivateKey.generate(); return self.keys[site].public_key()
    def login(self, site_in_address_bar, challenge):             # the browser fills in the site, not the user
        key = self.keys.get(site_in_address_bar)
        return key and key.sign(hashlib.sha256(site_in_address_bar.encode() + challenge).digest())

phone = Phone(); public = phone.register("bank.example"); challenge = os.urandom(32)
def server_accepts(sig):
    try: public.verify(sig, hashlib.sha256(b"bank.example" + challenge).digest()); return True
    except InvalidSignature: return False
print("real site: ", server_accepts(phone.login("bank.example", challenge)))
print("false site:", phone.login("bank-example.com", challenge), "(there is no key for this name)")
```
```text
real site:  True
false site: None (there is no key for this name)
```

The challenge is new each time, so a recorded answer is worthless. On phones the private key lies in a protected chip and is released by a fingerprint or a face. The site never learns either.

## Machines log in too

A training job needs access to a bucket, a pipeline has to publish a package. The old way is a password in a file. The better way: the platform vouches for the job. GitHub Actions, Kubernetes and every cloud can issue a signed statement such as "this is the release workflow of repository X", valid for a few minutes, and the other side exchanges it for a temporary permission. This is called **workload identity**, and on PyPI *Trusted Publishing*. There is no key left that could be stolen. After its incident in March 2026 `litellm` changed to it.

## For your own accounts

1. A password manager, and a passkey wherever it is offered.
2. Your e-mail account first. It can reset all the others.
3. Two security keys, one of them in a drawer.
4. Look at the list of connected apps and devices once a year and throw out what you do not know.
