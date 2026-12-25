---
title: Public keys and signatures
dek: A pair of keys solves two problems that one key cannot. Two strangers can agree on a secret while everybody is listening, and anybody can check who signed something.
sum:
  - "**Key exchange** (X25519, ML-KEM) gives two parties a shared secret. **Signatures** (Ed25519, ML-DSA) prove who made something and that it is unchanged."
  - "Sign with the private key, check with the public one. The private key never moves."
  - "A public key is worth nothing until you know whose it is. Certificates and transparency logs answer that."
  - "Quantum computers would break today's methods. **ML-KEM** and **ML-DSA** are the standardized replacements, and key exchange should move first, because traffic can be recorded now and opened later."
near:
  - { u: "math/", t: "Mathematics", w: "Modular arithmetic and lattices." }
  - { u: "export/18_shipping", t: "Export: Shipping", w: "Signing a model release." }
quiz:
  - { q: "You get a file, a signature and a public key in the same archive. The signature checks out. What do you know?", a: "Only that whoever owns the matching private key signed this file. Not who that is. The public key has to reach you in another, trusted way." }
  - { q: "Why does key exchange need to change earlier than signatures?", a: "Somebody can record encrypted traffic today and decrypt it when a quantum computer exists. A signature only has to hold at the moment when it is checked." }
  - { q: "What does *hybrid* mean in X25519MLKEM768?", a: "Both methods are used and their results are mixed. The secret is safe as long as at least one of them holds, the old and well-tested one or the new one." }
ten: |
  Suppose you give all your friends open padlocks, and only you have the key. Anyone can put a letter into a box and snap your padlock shut. From then on only you can open it. Nobody ever had to send you a key.

  It also works the other way round. You have a stamp that only you own, and everybody has a card that shows what it looks like. If a letter carries the stamp, they all know it is from you.
try: "Send a locked box back and forth with two padlocks, one each, without ever handing over a key. It works in three trips. Can you find out how?"
src: [fips-203, fips-204, dh-paper, rfc-8032, crypto-lib, sigstore, nist-ir-8547]
---

## Agreeing in public

```python
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey

ann, ben = X25519PrivateKey.generate(), X25519PrivateKey.generate()
# the two public keys are sent openly
secret_a = ann.exchange(ben.public_key())
secret_b = ben.exchange(ann.public_key())
print("the same secret:", secret_a == secret_b, " ", len(secret_a), "bytes, never sent")
```
```text
the same secret: True   32 bytes, never sent
```

<figure class="plate" data-fig="dh"><figcaption><b>The same idea with small numbers.</b> Both raise 5 to a secret power and keep the remainder after division by 23. Each then does it again with what the other one sent.</figcaption></figure>

<div class="lab" data-lab="dhlab"></div>

A listener sees both public values and would have to find the secret exponent. With 23 this takes a moment. With numbers of 256 bits on a suitable curve no known computer can do it.

## Signing

```python
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.exceptions import InvalidSignature

release_key = Ed25519PrivateKey.generate()
model = b"\x00" * 1000 + b"these are the weights"
signature = release_key.sign(model)
print(len(signature), "bytes")

def check(data):
    try: release_key.public_key().verify(signature, data); return "genuine"
    except InvalidSignature: return "NOT genuine"
print(check(model), "/", check(model + b"!"))
```
```text
64 bytes
genuine / NOT genuine
```

Only the holder of the private key can make the signature. Everybody can check it. That is the difference from the MAC in [chapter 4](./04_hashes.md), where both sides have the same key and either could have made it.

## After quantum computers

A large quantum computer would break RSA, Diffie-Hellman and elliptic curves. None exists that could, and nobody knows when one will. But traffic can be stored. In 2024 NIST published the first standards that rest on a different problem, the search for short vectors in lattices:

```python
from cryptography.hazmat.primitives.asymmetric import mlkem, mldsa, x25519, ed25519

k = mlkem.MLKEM768PrivateKey.generate()
secret, packet = k.public_key().encapsulate()                    # the sender makes the secret and wraps it
print("ML-KEM-768: same secret", k.decapsulate(packet) == secret)

s = mldsa.MLDSA65PrivateKey.generate(); sig = s.sign(b"model v7"); s.public_key().verify(sig, b"model v7")
raw = lambda key: len(key.public_key().public_bytes_raw())
print("                public key   sent / signature")
print(f"X25519          {raw(x25519.X25519PrivateKey.generate()):6}       {32:6} bytes")
print(f"ML-KEM-768      {raw(k):6}       {len(packet):6} bytes")
print(f"Ed25519         {raw(ed25519.Ed25519PrivateKey.generate()):6}       {64:6} bytes")
print(f"ML-DSA-65       {raw(s):6}       {len(sig):6} bytes")
```
```text
ML-KEM-768: same secret True
                public key   sent / signature
X25519              32           32 bytes
ML-KEM-768        1184         1088 bytes
Ed25519             32           64 bytes
ML-DSA-65         1952         3309 bytes
```

The new ones are just as fast and much larger. For key exchange that is acceptable, and browsers, OpenSSL 3.5 and large websites already use the mixture **X25519MLKEM768** by default. For signatures the size hurts more, since a TLS connection carries several of them, and the change is only beginning. NIST wants the old methods to be phased out by 2035.

## Whose key is it?

This is the harder half. There are three common answers:

- **Certificates.** An authority that everyone trusts signs the statement "this key belongs to example.com". [Chapter 7](./07_tls.md).
- **First use.** SSH shows you the key at the first contact and complains if it changes.
- **Identity and a public log.** With **Sigstore** you sign with your ordinary login. A key that lives for ten minutes makes the signature, and the event is written into a log that anybody can search and nobody can change. PyPI, npm and model hubs use this, because no one has to look after a key for years.
