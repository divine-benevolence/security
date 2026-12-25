#!/usr/bin/env python3
"""Record the targeted change of chapter 16 for a few digits, so that the lab can show it. Writes assets/js/data.js."""
import json, pathlib, sys
root = pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0, str(root / "code"))
import torch, net
m = net.load(); x, y, xt, yt = net.digits(); out = []
for d in (3, 8, 4, 9, 1, 5):
    i = next(i for i in range(len(xt)) if yt[i] == d and m(xt[i:i + 1]).argmax() == d and i > 5)
    a = xt[i:i + 1].clone().requires_grad_(True); torch.nn.functional.cross_entropy(m(a), yt[i:i + 1]).backward(); g = a.grad.sign()
    torch.manual_seed(1); r = (torch.randint(0, 2, g.shape) * 2 - 1).float(); res = {"g": [], "r": []}
    for k in range(0, 9):
        for n, s in (("g", g), ("r", r)): p = m((xt[i:i + 1] + k * .03 * s).clamp(0, 1)).softmax(1)[0]; res[n].append([round(float(v), 3) for v in p])
    out.append({"d": d, "x": [round(float(v), 3) for v in xt[i].flatten()], "g": [int(v) for v in g.flatten()], "r": [int(v) for v in r.flatten()], "p": res})
    print(d, [int(torch.tensor(v).argmax()) for v in res["g"]], [int(torch.tensor(v).argmax()) for v in res["r"]])
(root / "assets/js/data.js").write_text("/* Recorded by tools/make_data.py. */\nV.D = " + json.dumps({"fgsm": out}, separators=(",", ":")) + ";\n")
