---
title: TLS
dek: Before your browser sends the first letter of a password, two machines that have never met agree on a key, and one of them proves its name. It takes one round trip.
sum:
  - "TLS gives you three things: nobody can read along, nobody can change anything, and you are talking to the server with that name."
  - "A **certificate** ties a name to a public key. It is signed by an authority that your system trusts."
  - "Certificates now last at most 200 days, from March 2027 100 days, from 2029 47 days. Renewal has to be automatic."
  - "`verify=False` switches off the third property and with it the other two."
near:
  - { u: "software/07_api_design_and_rest", t: "Software: API design", w: "What travels through the tunnel." }
  - { u: "inference/09_serving_and_middleware", t: "Inference: Serving", w: "Where TLS ends in front of a model." }
quiz:
  - { q: "The padlock is shown. Can the page still be a fraud?", a: "Yes. The padlock says that you are connected to the name in the address bar. If the name is `paypa1.com`, it is a secure connection to a fraudster." }
  - { q: "Why does `verify=False` make encryption pointless?", a: "Someone in the middle can present a certificate of their own. You then encrypt perfectly, for the wrong person, who reads everything and passes it on." }
  - { q: "What does mutual TLS add?", a: "The client shows a certificate as well. Services inside a data centre use it to know which other service is calling." }
ten: |
  You call your aunt, whom you have never met. How do you know it is really her? She holds up a card that your mother has signed, and you know your mother's signature.

  Then the two of you invent a secret language, there and then, that nobody else can understand. You tell each other what you wanted to say. When you hang up, you both forget the language. Next time you make a new one.
try: "Agree on a new secret sign with a friend each day, so that yesterday's is useless. What do you need so that a stranger cannot join in the agreeing?"
src: [rfc-8446, cab-sc081, letsencrypt, crypto-lib, openssl-35, zero-trust]
---

<figure class="plate" data-fig="handshake"><figcaption><b>TLS 1.3 in one round trip.</b> From the second message on everything is encrypted, even the certificate.</figcaption></figure>

This is a real handshake, between a server and a client in one Python program, with a certificate authority made on the spot:

```python
import datetime as dt, socket, ssl, threading
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization as ser
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID

now = dt.datetime.now(dt.timezone.utc)
def certificate(name, issuer=None, ca=False, days=47):
    key = ec.generate_private_key(ec.SECP256R1()); subject = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, name)])
    b = (x509.CertificateBuilder().subject_name(subject).issuer_name(issuer[0].subject if issuer else subject).public_key(key.public_key())
         .serial_number(x509.random_serial_number()).not_valid_before(now).not_valid_after(now + dt.timedelta(days))
         .add_extension(x509.BasicConstraints(ca, None), True).add_extension(x509.SubjectAlternativeName([x509.DNSName(name)]), False))
    if ca: b = b.add_extension(x509.KeyUsage(False, False, False, False, False, True, True, False, False), True).add_extension(x509.SubjectKeyIdentifier.from_public_key(key.public_key()), False)
    else: b = b.add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(issuer[1].public_key()), False)
    return b.sign(issuer[1] if issuer else key, hashes.SHA256()), key
ca = certificate("Our Own Authority", ca=True); cert, key = certificate("models.example", ca)
pem = lambda c: c.public_bytes(ser.Encoding.PEM)
open("ca.pem", "wb").write(pem(ca[0])); open("srv.pem", "wb").write(pem(cert) + key.private_bytes(ser.Encoding.PEM, ser.PrivateFormat.PKCS8, ser.NoEncryption()))

def serve(sock):
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); ctx.load_cert_chain("srv.pem")
    while True:
        c, _ = sock.accept()
        try:
            with ctx.wrap_socket(c, server_side=True) as t: t.sendall(b"hello, encrypted")
        except (ssl.SSLError, OSError): pass
sock = socket.create_server(("127.0.0.1", 0)); threading.Thread(target=serve, args=(sock,), daemon=True).start()

def connect(name, trust):
    ctx = ssl.create_default_context(cafile=trust) if trust else ssl.create_default_context()
    try:
        with ctx.wrap_socket(socket.create_connection(sock.getsockname()), server_hostname=name) as t:
            return f"{t.version()}, {t.cipher()[0]}: {t.recv(99).decode()}"
    except ssl.SSLCertVerificationError as e: return "refused: " + e.verify_message.split(",")[0]
print("right name, known authority  ", connect("models.example", "ca.pem"))
print("wrong name                   ", connect("bank.example", "ca.pem"))
print("unknown authority            ", connect("models.example", None))
```
```text
right name, known authority   TLSv1.3, TLS_AES_256_GCM_SHA384: hello, encrypted
wrong name                    refused: Hostname mismatch
unknown authority             refused: unable to get local issuer certificate
```

The last two refusals are the whole point. Encryption alone would have worked in all three cases.

## A chain of signatures

Your system comes with about 150 **root certificates**. A root signs an intermediate, the intermediate signs the server's certificate. The client follows the chain up to a root it knows. It also looks at the name, the dates, and proofs that the certificate was entered in a public **transparency log**. Through these logs, a company can notice when somebody has a certificate issued for its name.

<div class="lab" data-lab="certs"></div>

## Shorter and shorter

<figure class="plate" data-fig="lifetimes"><figcaption><b>How long a public certificate may last.</b> Decided by the browser makers and authorities in 2025.</figcaption></figure>

A stolen certificate is useful until it expires, and withdrawing one has never worked reliably. So the time is being cut. With 47 days nobody can renew by hand. Let `certbot`, Caddy, or your cloud provider do it through the **ACME** protocol, and set an alarm for the day when the renewal fails. Expired certificates are one of the most common causes of outages that nobody attacked.

## In your own code

- Leave verification on. For an internal authority give its certificate as `cafile`; do not switch off the check.
- Accept TLS 1.2 and 1.3 only. `ssl.create_default_context()` does that.
- Encrypt inside the data centre as well. [Chapter 10](./10_networks.md) explains why the inside is not friendlier than the outside.
