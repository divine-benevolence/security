---
title: "Names, scores and laws"
dek: Security people talk in abbreviations. Here are the ones you need, and the question that each of them answers.
sum:
  - "**CVE** is a name for one hole. **CWE** is the kind of mistake. **CVSS** says how bad, **EPSS** how likely, **KEV** whether it is already happening."
  - "Patch in this order: on the KEV list and reachable from outside, then high EPSS, then the rest."
  - "**ATT&CK** and **ATLAS** describe what attackers do, **NIST CSF** and **CIS** what defenders should do."
near:
  - { u: "timeline/", t: "AI Timeline", w: "Where the incidents of this guide belong in time." }
  - { u: "metrics/", t: "Metrics", w: "Why one score rarely says what you want to know." }
quiz:
  - { q: "A hole has CVSS 9.8, and EPSS says 0.1 percent. Another has 7.5 and is on the KEV list. Which first?", a: "The second. It is being exploited right now. CVSS measures what would happen, not whether it will." }
ten: |
  Doctors have a name for each illness so that all doctors in the world mean the same thing. They have a scale for how bad it is. And they have a list of what is going round at the moment.

  These are three different things. A very bad illness that hardly anybody catches is less urgent than the flu in your own class.
try: "Think of three things that could go wrong tomorrow. Give each one a number from 1 to 10 for how bad and another for how likely. Which do you take care of first?"
src: [cve, cvss4, epss, kev, attack, atlas, nist-csf, cra-reporting, gdpr]
---

## About one hole

<figure class="plate" data-fig="score4"><figcaption><b>Four questions about the same weakness.</b> Only together do they tell you what to do on Monday.</figcaption></figure>

| Name | Question | Looks like |
| --- | --- | --- |
| CVE | Which hole? | `CVE-2026-33634` |
| CWE | What kind of mistake? | `CWE-502`, unsafe deserialization |
| CVSS | How bad would it be? | 0 to 10, version 4.0 |
| EPSS | How likely is an attack in the next 30 days? | 0 to 100 percent |
| KEV | Is it being exploited? | yes, with a date by which to patch |

<div class="lab" data-lab="triage"></div>

## About attackers

| Name | What it is |
| --- | --- |
| MITRE ATT&CK | catalogue of techniques, phase by phase |
| MITRE ATLAS | the same for AI systems |
| OWASP Top 10 | the most common weaknesses of web applications, last edition 2025 |
| OWASP GenAI LLM Top 10 | the same for language models, edition of August 2026 |
| OWASP Top 10 for Agentic Applications | for agents, December 2025 |

## About defenders

| Name | What it is |
| --- | --- |
| NIST CSF 2.0 | six functions: govern, identify, protect, detect, respond, recover |
| NIST SP 800-61 | how to handle incidents |
| NIST AI 100-2 | names for attacks on machine learning |
| CIS Controls | a list of measures, ordered by urgency |
| SLSA | levels for trustworthy builds |
| ISO 27001, SOC 2 | proof for customers that you have processes |

## Laws, very briefly

Not legal advice, and as of December 2026.

| Name | Concerns | Remember |
| --- | --- | --- |
| GDPR | personal data in the EU | 72 hours; purpose; deletion |
| Cyber Resilience Act | products with digital parts in the EU | reports since September 2026, everything from December 2027 |
| NIS2 | important companies in the EU | duties for management too |
| AI Act | AI systems in the EU | duties depend on the use; dates have been moved, so look them up |
| PDPA | personal data in Singapore | report within three days if many people or serious harm are concerned |
