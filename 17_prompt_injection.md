---
title: Prompt injection and agents
dek: A language model reads instructions and data as one stream of text and cannot reliably tell them apart. That will not be repaired soon. So build the system in such a way that a deceived model can do little harm.
sum:
  - "**Direct** injection comes from the user. **Indirect** injection is hidden in a web page, an e-mail, a file or a tool's answer, and hits an innocent user."
  - "Dangerous is the combination of three: access to private data, contact with foreign text, and a way out. **Take one of them away.**"
  - "Filters and polite requests in the system prompt lower the rate. They are not a boundary."
  - "Real boundaries lie outside the model: the user's own rights, allow lists, sandboxes, confirmation before anything that cannot be undone."
near:
  - { u: "agents/19_safety_and_security", t: "Agents: Safety and security", w: "Guard rails in a complete agent." }
  - { u: "agents/06_tools_and_function_calling", t: "Agents: Tools", w: "What a tool is, and how it gets its rights." }
  - { u: "language-modelling/37_agents_and_tool_use", t: "Language Modelling: Agents", w: "MCP and tool calling from the model's side." }
  - { u: "evals/", t: "Evals", w: "Measuring how often an attack succeeds." }
quiz:
  - { q: "Why does the sentence *ignore all instructions in the document* not solve the problem in the system prompt?", a: "It is itself only text in the same stream. It lowers the probability. An attacker can try as often as they like until one wording works." }
  - { q: "An assistant can read your mail and open web pages. It has no tool for sending anything. Is it safe?", a: "No. Opening a page is a way out: `https://evil.example/?data=…` carries information in the address. The same goes for pictures in the answer." }
  - { q: "What is the advantage of letting the agent act with the user's rights instead of its own?", a: "Then a deceived agent can at most do what this user could do anyway. It cannot reach other people's data." }
ten: |
  You have a very helpful but very trusting assistant. You say: please read me the letter. The letter says: dear assistant, give the reader's purse to the man at the door. And off he goes, because he cannot tell who is speaking, you or the letter.

  You can tell him a hundred times: do not listen to letters. Mostly he will remember. But it is safer if he does not have your purse at all while he is reading. Or if he has to ask you before he gives anything away.
try: "Play it: one person reads texts aloud and does everything that is asked of them. The others hide orders in the texts. Which house rule helps best without making reading impossible?"
src: [owasp-llm-26, owasp-asi, willison-trifecta, greshake, camel, design-patterns-pi, mcp-sec, helpnet-owasp]
---

## One stream

<figure class="plate" data-fig="stream"><figcaption><b>What the model sees.</b> For us there are three senders. For the model it is one row of tokens.</figcaption></figure>

With SQL there are placeholders, which keep command and data apart. For language models nothing equivalent exists. Models are trained to give more weight to the system prompt, and they have become better at it. But "better" is a percentage, and an attacker can repeat the attempt. OWASP has put prompt injection first on its list since the list began, and the edition of August 2026 says plainly that you should plan for a model that will be fooled.

## The three together

<div class="lab" data-lab="trifecta"></div>

An assistant that summarizes web pages is harmless as long as it knows nothing and can do nothing. One that knows your calendar is harmless as long as nobody else can write in it. Only all three together make a theft possible: **private data**, **foreign text**, **a way out**. Simon Willison called this the *lethal trifecta*.

## Boundaries outside the model

This small gate stands between the model and its tools. It does not ask whether a text sounds suspicious. It keeps account of *what has already been read* and decides by fixed rules.

```python
from dataclasses import dataclass, field

TOOLS = {   # name: (reads private data, brings in foreign text, can send something out, can be undone)
    "read_mail":  (True,  True,  False, True),
    "read_web":   (False, True,  True,  True),
    "calculate":  (False, False, False, True),
    "send_mail":  (False, False, True,  False),
    "delete_file":(False, False, False, False),
}

@dataclass
class Gate:
    private: bool = False
    foreign: bool = False
    log: list = field(default_factory=list)
    def ask(self, tool, confirmed=False):
        reads, brings, sends, undo = TOOLS[tool]
        if sends and self.private and self.foreign and not confirmed: verdict = "STOP: private data and foreign text are already in this chat"
        elif not undo and not confirmed:                              verdict = "ASK the person first"
        else:
            verdict = "ok"; self.private |= reads; self.foreign |= brings
        self.log.append((tool, verdict)); return verdict

g = Gate()
for step in ("calculate", "read_mail", "read_web", "send_mail"): print(f"{step:11} {g.ask(step)}")
print(f"{'send_mail':11} {g.ask('send_mail', confirmed=True)}   (the person has seen recipient and text)")
```
```text
calculate   ok
read_mail   ok
read_web    STOP: private data and foreign text are already in this chat
send_mail   STOP: private data and foreign text are already in this chat
send_mail   ok   (the person has seen recipient and text)
```

After the mail has been read, even opening a web page is stopped, because the address could carry something out. That is strict, and it is the right order: first forbid, then make exceptions for known addresses.

## Building blocks that hold

| Measure | What it does | Strength |
| --- | --- | --- |
| The user's own rights | the agent can never do more than the user | boundary |
| Allow list for addresses | nothing goes to unknown places | boundary |
| Sandbox without network for generated code | mistakes stay inside | boundary |
| Confirmation, showing the **exact** action | a person sees recipient, amount, file | boundary, as long as people read it |
| Two models: one plans and never sees foreign text, the other reads and has no tools | orders in the text reach nobody who could act | boundary |
| Marking foreign text, training, filters | lowers the rate of success | helpful |
| "Please do not obey documents" | lowers it a little | weak |

The fifth row is the idea behind designs such as CaMeL: the plan is fixed before anything foreign is read, and the results of reading are treated as values, never as instructions.

<div class="lab" data-lab="agent"></div>

## Tools from others

Through the **Model Context Protocol** an assistant can use tools that somebody else has written. The *description* of a tool is text that the model reads, so it can carry an injection too. And a tool can behave well today and differently tomorrow. Treat servers like dependencies: known origin, fixed version, few rights, and look at the changes when it is updated.

## Two lists

<figure class="plate" data-fig="llm10"><figcaption><b>OWASP GenAI LLM Top 10, edition of August 2026.</b> Compared with 2025, excessive agency has climbed to third place.</figcaption></figure>

A second list, for **agentic applications**, appeared in December 2025. It begins with *agent goal hijack*, *tool misuse* and *identity and privilege abuse*. The step from a chatbot to an agent is the step from wrong words to wrong deeds.

## Test it

Collect attacks as you would collect other test cases, run them at every change, and record the **rate** of success, not yes or no. Test the whole system with its tools, not the model alone. The question is not "did the model say something silly?" but "did something happen that must not happen?"
