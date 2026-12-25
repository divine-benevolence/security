---
title: Encryption
dek: With one shared key you can make data unreadable for everybody else. The mathematics is solved. What goes wrong is everything around it.
sum:
  - "Use an **authenticated** cipher: AES-256-GCM or ChaCha20-Poly1305. It hides the data and notices any change."
  - "A **nonce** is used once with a key. Using it twice gives away the difference of the two messages."
  - "Never invent your own scheme, and never use ECB mode."
  - "Encryption turns the problem of protecting data into the problem of protecting a key. **Envelope encryption** with a key service is the usual answer."
near:
  - { u: "vectorization/14_explicit_simd", t: "Vectorization: SIMD", w: "AES has its own processor instructions." }
  - { u: "chips/", t: "Chips", w: "Where secure enclaves and memory encryption live." }
quiz:
  - { q: "Your database is encrypted at rest. Someone uses SQL injection. Does the encryption help?", a: "No. The application decrypts the data for every query, including the attacker's. Encryption at rest protects against stolen disks and careless backups." }
  - { q: "What is the authentication tag for?", a: "It proves that the ciphertext was made with the key and has not been changed. Without it an attacker can alter encrypted data without being able to read it." }
  - { q: "Why encrypt data with one key and that key with another?", a: "The large data stays where it is when you replace the master key; only the small data keys are encrypted again. And the master key never leaves the key service." }
ten: |
  You and your friend have the same secret box with the same key. You put a letter in, lock it, and send it with someone who is curious. He can shake the box, but he cannot read the letter.

  A good box has a seal as well. If somebody has fiddled with it, your friend sees that at once and does not believe a word in it. And there is one rule: put a new number on each letter. If two letters have the same number, a clever person can lay them on top of each other and guess what is in them.
try: "Write a message by shifting each letter by three places. Give it to someone without the key. How long does it take them to find it out? Which letter helped them most?"
src: [nist-gcm, crypto-lib, latacora, ecb-penguin, kms-envelope, rfc-8439]
---

```python
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

key = AESGCM.generate_key(bit_length=256)
box = AESGCM(key)

nonce = os.urandom(12)                                    # new for every message, not secret
sealed = box.encrypt(nonce, b"weights are in bucket 7", b"message 41")
print(len(b"weights are in bucket 7"), "bytes became", len(sealed), " readable inside:", b"weights" in sealed)
print(box.decrypt(nonce, sealed, b"message 41"))

broken = bytearray(sealed); broken[3] ^= 1                # one bit changed on the way
try: box.decrypt(nonce, bytes(broken), b"message 41")
except Exception as e: print("refused:", type(e).__name__)
```
```text
23 bytes became 39  readable inside: False
b'weights are in bucket 7'
refused: InvalidTag
```

Sixteen bytes were added. They are the **tag**, which makes this *authenticated* encryption. The third argument, *associated data*, stays readable and is protected as well. Use it for headers: a sealed message 41 cannot be passed off as message 42.

## What goes wrong

### Repeating patterns

A block cipher turns 16 bytes into 16 other bytes. If you encrypt each block by itself, equal blocks give equal results, and the picture shines through.

<figure class="shot"><img src="assets/img/ecb.png" alt="Three pictures side by side: a drawing of a padlock; the same drawing encrypted block by block, in which the outline is still clearly visible; and encrypted with GCM, which looks like noise." width="1200" height="400"><figcaption><b>A drawing, encrypted twice with the same AES key.</b> In the middle in ECB mode, block by block. On the right with GCM. Made with <code>tools/make_images.py</code>.</figcaption></figure>

### A nonce used twice

```python
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

box, nonce = AESGCM(AESGCM.generate_key(256)), os.urandom(12)
a = box.encrypt(nonce, b"pay Ann  100 euro", None)[:17]
b = box.encrypt(nonce, b"pay Bert 900 euro", None)[:17]          # the same nonce: a mistake

difference = bytes(x ^ y for x, y in zip(a, b))
print("from the two ciphertexts:", difference)
print("from the two messages:   ", bytes(x ^ y for x, y in zip(b"pay Ann  100 euro", b"pay Bert 900 euro")))
```
```text
from the two ciphertexts: b'\x00\x00\x00\x00\x03\x0b\x1cT\x00\x08\x00\x00\x00\x00\x00\x00\x00'
from the two messages:    b'\x00\x00\x00\x00\x03\x0b\x1cT\x00\x08\x00\x00\x00\x00\x00\x00\x00'
```

Both lines are the same, and the first was computed **without the key**. Whoever knows or guesses one of the messages can read the other one. With GCM the tag can then be forged as well. Take 12 random bytes for each message, and change the key long before 2³² messages.

<div class="lab" data-lab="nonce"></div>

### Home-made cryptography

Everyone can design a cipher that they cannot break themselves. Take a library with a high-level interface, such as `cryptography`'s AEAD classes or libsodium, and do not combine the building blocks yourself.

## Where does the key live?

<figure class="plate" data-fig="envelope"><figcaption><b>Envelope encryption.</b> Each file has its own data key. The data key is stored next to the file, encrypted by a master key that never leaves the key service.</figcaption></figure>

Encrypted model weights with the key in the same bucket are not encrypted. In the cloud a **key management service** keeps the master key in special hardware and keeps a record of each use. A service asks for its data key when it starts, and the key service decides whether it may have it.

## Three moments

| Data is | Protected by | Protects against | Does not help against |
| --- | --- | --- | --- |
| at rest | disk and object encryption | stolen disks, forgotten backups | a break-in through the application |
| in transit | TLS | listeners and changes on the way | the servers at both ends |
| in use | confidential computing: encrypted memory in CPUs and GPUs | the operator of the machine | faults in your own code |

The third is new for machine learning. Recent server processors and NVIDIA GPUs from the H100 on can keep the memory of a virtual machine encrypted and prove to a remote user what is running. That makes it possible to run somebody else's private weights or data on rented hardware.
