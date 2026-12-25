---
title: Permissions
dek: Knowing who somebody is does not say what they may do. Broken access control has been first on the list of web risks for years, and the reason is nearly always a check that somebody forgot.
sum:
  - "**Least privilege**: exactly the rights needed, for as long as needed."
  - "Check on the server, at every request, for the **object** and not only for the action. The user interface is not a check."
  - "Deny by default. A missing rule has to mean no."
  - "A token is money in cash. Keep it short-lived, limited to one purpose and one recipient."
near:
  - { u: "software/07_api_design_and_rest", t: "Software: API design", w: "Where the checks belong in an API." }
  - { u: "agents/19_safety_and_security", t: "Agents: Safety", w: "Permissions for a program that improvises." }
quiz:
  - { q: "`GET /runs/1042` shows your training run. You change the number to 1043 and see someone else's. What was forgotten?", a: "The check whether run 1043 belongs to you. The server checked that you are logged in, not whether you may see this object. Random identifiers make guessing harder and are no replacement for the check." }
  - { q: "What is wrong with giving the notebook server the cloud role `Administrator` because it is quicker?", a: "Everybody who can run a cell is now an administrator, and so is every package installed in the notebook." }
  - { q: "Why does a JWT library need a fixed list of allowed algorithms?", a: "The token itself says how it was signed. If the library believes it, an attacker can write *none* or switch to another kind of key." }
ten: |
  At school everyone may use the library. But only you may read the letters in your own locker, and only the caretaker has the key to the boiler room.

  Now a new boy says: I go to this school. That is true. Does it mean he may open your locker? No. Someone has to look each time: who are you, and does this belong to you? If the caretaker is too lazy and gives everybody the big key ring, it goes well for a long time. Until it does not.
try: "Make a list for your home: who may do what? Fridge, television, your diary, the car. Is there a rule that everybody knows but nobody ever said?"
src: [owasp-25, saltzer, rfc-8725, oauth-bcp, zanzibar, cedar]
---

## The forgotten question

```python
runs = {1042: {"owner": "ann", "loss": 0.31}, 1043: {"owner": "ben", "loss": 0.12, "note": "secret dataset"}}

def get_run_wrong(user, run_id):
    if user is None: raise PermissionError("please log in")
    return runs[run_id]                                  # logged in, but whose run is it?

def get_run(user, run_id):
    run = runs.get(run_id)
    if run is None or run["owner"] != user: raise PermissionError("no such run")   # the same answer in both cases
    return run

print("wrong:", get_run_wrong("ann", 1043))
try: get_run("ann", 1043)
except PermissionError as e: print("right:", e)
```
```text
wrong: {'owner': 'ben', 'loss': 0.12, 'note': 'secret dataset'}
right: no such run
```

This is the most common serious mistake in web applications, and no scanner finds it easily, because the program does exactly what it was told. Two habits help. Ask for the object **through** the user: `user.runs.get(1043)` instead of `runs.get(1043)`. And write a test for every endpoint in which the wrong person asks.

## Three models

| Model | Rule | Good for |
| --- | --- | --- |
| Roles (RBAC) | editors may edit | a few clear groups |
| Attributes (ABAC) | doctors may read files of their own ward during their shift | rules with conditions |
| Relations (ReBAC) | whoever may see the folder may see what is in it | sharing, as in Google Drive |

Whichever you choose, put the rules in **one place** that every request goes through, and not in fifty `if`s.

<div class="lab" data-lab="iam"></div>

## Tokens

After the login the client carries a token. A **JWT** is a signed note that anybody can read and nobody can change:

```python
import base64, json, time, jwt

key = "a-long-random-secret-of-at-least-32-bytes!"
token = jwt.encode({"sub": "ann", "aud": "training-api", "scope": "runs:read", "exp": int(time.time()) + 600}, key, algorithm="HS256")
head, body, sig = token.split(".")
print("anyone can read it:", json.loads(base64.urlsafe_b64decode(body + "=="))["sub"], json.loads(base64.urlsafe_b64decode(body + "=="))["scope"])

forged = json.loads(base64.urlsafe_b64decode(body + "==")) | {"sub": "admin"}
bad = head + "." + base64.urlsafe_b64encode(json.dumps(forged).encode()).decode().rstrip("=") + "." + sig
for name, t, aud in (("genuine", token, "training-api"), ("changed", bad, "training-api"), ("sent to another service", token, "billing-api")):
    try: print(f"{name}: hello {jwt.decode(t, key, algorithms=['HS256'], audience=aud)['sub']}")
    except jwt.InvalidTokenError as e: print(f"{name}: {type(e).__name__}")
```
```text
anyone can read it: ann runs:read
genuine: hello ann
changed: InvalidSignatureError
sent to another service: InvalidAudienceError
```

Four things make a token bearable: an end (`exp`), a recipient (`aud`), a narrow purpose (`scope`), and a fixed algorithm on the checking side. Do not put anything secret into it.

## As little as possible

<figure class="plate" data-fig="blast"><figcaption><b>What a stolen notebook token opens.</b> On the left with the comfortable role, on the right with the exact one. The theft is the same.</figcaption></figure>

Rights grow by themselves. Somebody needs something quickly, gets it, and keeps it for ever. Three remedies:

- **Expiry by default.** Rights for a task end with the task.
- **Look at usage.** Every cloud can show which rights a role has used in the last 90 days. Remove the others.
- **Two people** for what cannot be undone: deleting backups, changing the release key, opening the network.

<div class="pitfall" markdown="1">
**The helpful middleman.** A service with large rights does something for a user with small ones, and forgets to check *whose* wish it is carrying out. This is called the **confused deputy**. It is the central problem of agents with tools: the model holds the keys, and anybody whose text it reads can ask it for something.
</div>
