---
title: Checklist for an ML service
dek: Forty points for a team that trains models and offers them. Begin at the top. The first ten prevent more than the other thirty together.
sum:
  - "First day: passkeys, updates, no open ports, no keys in code, a tested backup."
  - "First month: pinned dependencies, small rights, safe model formats, limits per user."
  - "First quarter: threat model, incident drill, signed releases, tests against attacks."
near:
  - { u: "software/18_security_best_practices", t: "Software: Security best practices", w: "The same for ordinary software." }
  - { u: "agents/17_production_and_runtime", t: "Agents: Production", w: "The same for agents." }
quiz:
  - { q: "You have one afternoon. Which three points do you choose?", a: "Passkeys for all accounts that can publish or pay, automatic updates, and a search for keys in the code. Those three close the most common ways in." }
ten: |
  Before a plane takes off, the pilot goes through a list. She has flown a thousand times and knows everything by heart. She reads the list anyway, line by line. Not because she is stupid, but because everybody forgets something sometime.
try: "Write a list with five points for leaving the house. Use it for a week. How often did it save you?"
src: [cis-controls, nist-csf, owasp-25, owasp-llm-26, slsa]
---

<div class="lab" data-lab="score"></div>

<figure class="plate" data-fig="effort"><figcaption><b>What brings most for the least effort?</b> A judgement by the author of this guide, not a measurement. Begin at the top left.</figcaption></figure>

## Day one

1. Passkeys or security keys for e-mail, code hosting, cloud, package registries.
2. Automatic updates on laptops and servers.
3. No service on `0.0.0.0` without a login in front of it.
4. Secret scanning with push protection for every repository.
5. Disk encryption on every laptop.
6. One backup that cannot be deleted online, and a restore that was tried.
7. A spending limit and an alarm for cloud and GPU costs.
8. A list: what do we have, who looks after it?
9. One place where a finding can be reported, and a `SECURITY.md`.
10. Access removed on the day somebody leaves.

## Month one

11. Lock files with hashes, a cooldown of three days for new versions.
12. CI actions pinned to a commit, `permissions: read-all`.
13. Trusted Publishing instead of tokens.
14. Roles for people and services, no shared accounts.
15. Workload identity in place of long-lived keys.
16. Containers without root, read-only, with small images.
17. Outgoing connections limited to what is needed.
18. Only safetensors or GGUF from outside; pickles converted in isolation.
19. `trust_remote_code` only with a fixed revision and after reading.
20. Tokens and cost limited per user.
21. A test per endpoint in which the wrong user asks.
22. Logs in another place, without secrets, with a date for deletion.
23. Two honeytokens.
{: start="11"}

## Quarter one

24. A threat model with a drawing, renewed at each large change.
25. A data register: origin, licence, purpose, hash.
26. Models signed, signature checked on loading.
27. Agents with the user's rights, an allow list of addresses, confirmation before anything irreversible.
28. Generated code only in a sandbox with its own kernel.
29. A collection of attacks that runs at every change of model or prompt.
30. Output of models escaped or cleaned before it reaches a browser, shell or database.
31. Training data searched for keys, personal data and duplicates.
32. A plan for incidents on one page, and a drill.
33. A list of ingredients (SBOM) for each release.
{: start="24"}

## Then

34. Differential privacy where people's data is used for training.
35. Confidential computing where others' weights or data are used.
36. A test by someone from outside.
37. Post-quantum key exchange switched on: with OpenSSL 3.5 it is the default.
38. Reward for reports of weaknesses.
39. Exercises with the supplier who worries you most.
40. Go through this list again.
{: start="34"}
