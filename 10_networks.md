---
title: Networks
dek: The network is where strangers live. Offer as little as possible to it, and do not believe a request just because it comes from inside.
sum:
  - "Every open port is a door. Close what is not needed, and bind development servers to `127.0.0.1`, not to `0.0.0.0`."
  - "**Segments** limit how far somebody gets: public, application and data in separate networks with few allowed paths."
  - "**Zero trust**: no request is trusted because of where it comes from. Each one proves who it is."
  - "Control outgoing traffic too. Most thefts need a way out."
near:
  - { u: "nvidia/10_multi_gpu_interconnects", t: "NVIDIA: Interconnects", w: "The fast internal networks that have no locks of their own." }
  - { u: "inference/disaggregated_serving", t: "Inference: Disaggregated serving", w: "Many machines that have to trust each other." }
  - { u: "software/11_containerization_and_reproducibility", t: "Software: Containers", w: "Ports, bridges and what `-p` really does." }
quiz:
  - { q: "You start a notebook server with `--ip=0.0.0.0` on a cloud machine. Who can reach it?", a: "Everyone who can reach the machine's address, perhaps the whole internet. Bind it to `127.0.0.1` and use an SSH tunnel or a proxy with login." }
  - { q: "Why does a VPN not solve the problem?", a: "It moves the door. Whoever has a stolen laptop with VPN access is inside, and if everything inside trusts everything else, that is enough." }
  - { q: "A training container only needs one storage bucket. Which outgoing connections do you allow?", a: "To that bucket and the package mirror, nothing else. If a package turns out to be malicious, it cannot send your keys away." }
ten: |
  A house with twenty doors is hard to guard. So you wall up all of them except one or two.

  But that is not enough. In some houses anyone who has got through the front door may go anywhere, even into the bedrooms. It is better if every room has its own door, and if someone asks at each one: who are you? That sounds unfriendly. But the postman does not mind, because he only wants to go as far as the hall.
try: "Count all the ways into your home: doors, windows, cat flap, letter box. Which are open right now? Which one does nobody ever need?"
src: [zero-trust, cis-controls, ray-docs, dbir-26, wireguard, owasp-ssrf]
---

## Who is listening?

```python
import socket

def serve(address):
    s = socket.create_server((address, 0)); return s, s.getsockname()[1]

def reachable(host, port):
    try: socket.create_connection((host, port), timeout=1).close(); return "open"
    except OSError: return "closed"

probe = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); probe.connect(('192.0.2.1', 9))   # sends nothing
own = probe.getsockname()[0]                               # the address other machines see
for bind in ("127.0.0.1", "0.0.0.0"):
    s, port = serve(bind)
    print(f"bound to {bind:9}  from this machine: {reachable('127.0.0.1', port):6}  over the network address: {reachable(own, port)}")
    s.close()
```
```text
bound to 127.0.0.1  from this machine: open    over the network address: closed
bound to 0.0.0.0    from this machine: open    over the network address: open
```

`0.0.0.0` means "on all interfaces". Many tools for machine learning do this for convenience, and many have **no login at all**: notebook servers, experiment trackers, vector databases, inference servers, cluster dashboards. They were written for a private network. Search engines for open ports find them within hours.

```bash
ss -tlnp                 # Linux: which programs listen, and on which address?
```

<div class="lab" data-lab="fire"></div>

## Rooms with doors

<figure class="plate" data-fig="zones"><figcaption><b>Three zones.</b> Only the arrows that are drawn are allowed. A break-in at the edge does not reach the data.</figcaption></figure>

In the cloud these are subnets and security groups, in Kubernetes **network policies**. In Kubernetes every pod may talk to every other pod until somebody forbids it. The first policy of every cluster should therefore be "nothing is allowed", followed by the exceptions.

Clusters for training deserve special attention. The connections between GPU machines carry gradients and weights at hundreds of gigabits per second, usually **without encryption or login**, because both would cost speed. That is acceptable only if nobody else can get into this network. JAX has been able to secure at least its coordination service with mutual TLS since version 0.11.2.

## Zero trust

The old idea was a castle: hard outside, soft inside. The new one says that there is no inside.

| Castle | Zero trust |
| --- | --- |
| Inside the network means trusted | Every request carries an identity |
| VPN, then everything | Access to single applications |
| Checked once at the gate | Checked every time, with device and context |
| Internal traffic in clear text | TLS everywhere, on both sides |

You need not rebuild everything at once. Begin with the administrative tools: put a proxy with single sign-on in front of them and take them off the open network.

## The way out

After a break-in a program wants to do two things, fetch more tools and send data away. Both need outgoing connections. If a production container can reach only the three addresses it needs, most attack kits simply fail.

**Server-side request forgery** is the sister of this problem. A service fetches a URL for the user, for example a picture for a vision model, and the user enters an *internal* address:

```python
import ipaddress, socket
from urllib.parse import urlsplit

def safe_to_fetch(url):
    u = urlsplit(url)
    if u.scheme != "https" or not u.hostname: return False, "only https"
    try: ips = {ipaddress.ip_address(a[4][0]) for a in socket.getaddrinfo(u.hostname, 443)}
    except OSError: return False, "unknown name"
    bad = [ip for ip in ips if not ip.is_global]
    return (False, f"{bad[0]} is not a public address") if bad else (True, "ok")

for url in ("http://169.254.169.254/latest/meta-data/", "https://169.254.169.254/latest/", "https://127.0.0.1:8080/admin", "https://[::1]/", "https://10.0.0.7/model"):
    print(f"{url:42} {safe_to_fetch(url)}")
```
```text
http://169.254.169.254/latest/meta-data/   (False, 'only https')
https://169.254.169.254/latest/            (False, '169.254.169.254 is not a public address')
https://127.0.0.1:8080/admin               (False, '127.0.0.1 is not a public address')
https://[::1]/                             (False, '::1 is not a public address')
https://10.0.0.7/model                     (False, '10.0.0.7 is not a public address')
```

The address `169.254.169.254` is the metadata service of the cloud. In careless configurations it hands out the machine's credentials to anyone who asks from inside. The check above is a first line. The name could resolve to another address a moment later, so connect to the address you have checked, do not follow redirects blindly, and block the internal ranges in the network as well.
