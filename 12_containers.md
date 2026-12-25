---
title: Hosts and containers
dek: A container is an ordinary process with a narrow view. The view can be made very narrow, and most people leave it wide open.
sum:
  - "Run as a normal user, with a read-only file system and without extra capabilities. That is five lines."
  - "Small images have fewer holes. Build in one stage, ship another that contains only the result."
  - "A container is not a wall against hostile code. For that you need a sandbox with its own kernel: gVisor, Firecracker or a virtual machine."
  - "**Install updates.** The median company needed 43 days in 2025. Attackers need less."
near:
  - { u: "software/11_containerization_and_reproducibility", t: "Software: Containers", w: "Images, layers and builds from the ground up." }
  - { u: "agents/17_production_and_runtime", t: "Agents: Production", w: "Where generated code should run." }
  - { u: "nvidia/", t: "NVIDIA", w: "What a container needs in order to see a GPU." }
quiz:
  - { q: "What does mounting `/var/run/docker.sock` into a container mean?", a: "The container can start other containers, including one that has the host's disk. It is the same as giving it root on the host." }
  - { q: "Why does a multi-stage build make an image safer and not only smaller?", a: "Compilers, package managers and shells stay behind. After a break-in these are exactly the tools somebody would want to use." }
  - { q: "Your service runs Python code written by a language model. Is a hardened container enough?", a: "Not if the code may be hostile. All containers share the host's kernel, and a hole in the kernel is a way out. Use a sandbox with a kernel of its own, no network, and a time limit." }
ten: |
  A hamster lives in a cage in your room. It has its wheel and its food and thinks this is the whole world. If you forget to shut the cage door, it will be behind the cupboard by evening.

  The cage protects your room from the hamster only if it is shut, and only from a hamster. For a tiger you need something else. So always ask: what is in there, and how much do I trust it?
try: "Pack a lunch box for a picnic so that you need nothing else. Now take out everything that you would not really use. What is left? That is a small container."
src: [docker-sec, nsa-k8s, cis-controls, gvisor, dbir-26, slim-images]
---

## What a container may do

<figure class="plate" data-fig="iso"><figcaption><b>Four kinds of wall.</b> The further to the right, the less is shared with the host, and the more it costs to start.</figcaption></figure>

A container shares the kernel with the host. **Namespaces** give it its own view of processes, network and files, **cgroups** limit memory and processors, **capabilities** and **seccomp** limit what it may ask the kernel for. By default many of these are more generous than necessary.

```bash
docker run --rm --user 10001:10001 --read-only --tmpfs /tmp \
  --cap-drop ALL --security-opt no-new-privileges \
  --pids-limit 256 --memory 8g --network models-only \
  registry.example/serve@sha256:9f2c…
```

Line by line: not root, and nobody can drop a program into the file system. No special rights towards the kernel, and no way to get them back. It cannot starve its neighbours, and it only sees the network it needs. And it is exactly this image, named by its hash, not "latest".

<div class="lab" data-lab="harden"></div>

## A small image

```dockerfile
FROM python:3.13-slim AS build
WORKDIR /app
COPY requirements.lock .
RUN pip install --require-hashes --prefix=/install -r requirements.lock

FROM gcr.io/distroless/python3-debian13
COPY --from=build /install /usr/local
COPY serve.py /app/serve.py
USER nonroot
ENTRYPOINT ["python3", "/app/serve.py"]
```

The first stage has a package manager and a shell, the second has neither. Three things often go wrong here. `COPY . .` takes the `.env` file and the Git history along. A secret that was deleted in a later layer is still in the earlier one. And an image that was free of known holes in January has forty in June, so rebuild it regularly even if nothing changed.

## Limits you can feel

A small sandbox for a calculation, with means that every Linux has:

```python
import resource, subprocess, sys

def run_limited(code, seconds=2, mb=300):
    def limits():
        resource.setrlimit(resource.RLIMIT_CPU, (seconds, seconds))
        resource.setrlimit(resource.RLIMIT_AS, (mb * 2**20,) * 2)
        resource.setrlimit(resource.RLIMIT_NOFILE, (16, 16))
        resource.setrlimit(resource.RLIMIT_FSIZE, (0, 0))              # may not write files
    p = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, preexec_fn=limits, env={}, timeout=10)
    return p.stdout.strip() or (p.stderr.strip().splitlines() or [f"stopped by signal {-p.returncode}"])[-1]

print(run_limited("print(sum(range(10)))"))
print(run_limited("x = 'a' * 10**10"))
print(run_limited("while True: pass"))
print(run_limited("open('note.txt', 'w').write('hello')"))
```
```text
45
MemoryError
stopped by signal 9
OSError: [Errno 27] File too large
```

This keeps accidents in check: endless loops, too much memory, stray files. It is **not** protection against someone who wants to get out, because the program can still read files and open connections. For code from strangers or from a model use a real sandbox.

## The host underneath

- **Updates.** Automatic for the operating system, with a restart at night. According to Verizon's report the median time to patch a known hole rose from 32 to 43 days in 2025. Holes on the list of those already being exploited (KEV) should be closed within days.
- **Nothing that is not needed.** Every installed program is a possible hole.
- **SSH** only with keys or certificates, not from the open internet.
- **GPUs.** Drivers and the NVIDIA Container Toolkit run with high rights and have had serious holes of their own. They belong on the list for updates, too.
- **Kubernetes.** Pod Security Standards at the level *restricted*, a network policy that forbids everything, and no account that may do everything.
