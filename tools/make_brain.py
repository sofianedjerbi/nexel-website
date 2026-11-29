"""How the AI player thinks (research/progress.html): its parts as pixel boxes in four bands - what is a language
model (LLM), what is learned (RL), what is written code, and the game under them - with what passes between them, and
what each runs on. The learned band is its network as it is: what comes in, the eyes, the 384 numbers they make, and
the split into the body that acts and the critic that teaches it. The facts are nexel-agent's own (rl/voice.py,
rl/mind.py, rl/notes.py, rl/net.py, rl/encode.py, rl/train.py, rl/live.py)."""

import html

INK, CREAM = "#5b3f36", "#fff6e2"
LLM_T, RL_T, CODE_T, GAME_T = "#f6d3b8", "#cfe6cf", "#e9dcc4", "#c8dcea"
FONT = 'font-family="SproutPixel, monospace"'
BANDS = [(24, 150, LLM_T, "LLM - a language model"), (184, 440, RL_T, "RL - one network, learned by playing"),
         (474, 580, CODE_T, "CODE - written by hand"), (604, 676, GAME_T, "THE GAME")]
BOXES = [  # (x, y, w, h, name, what, fill, dashed)
    (76, 48, 150, 80, "Planner", "picks the next goal", CREAM, False),
    (366, 48, 150, 80, "Architect", "draws its home", CREAM, False),
    (656, 48, 150, 80, "Voice", "talks", CREAM, False),
    (76, 214, 140, 72, "Itself", "688: you, pack, goal", CREAM, False),
    (76, 330, 140, 72, "The land", "21x21 tile codes", CREAM, False),
    (226, 214, 110, 72, "128", "itself, read", RL_T, False),
    (488, 214, 66, 72, "256", "", RL_T, False),
    (578, 214, 92, 72, "218", "act scores", RL_T, False),
    (720, 214, 116, 72, "One act", "drawn by score", CREAM, False),
    (488, 330, 66, 72, "256", "", RL_T, True),
    (578, 330, 160, 72, "1 number", "how well it goes", CREAM, True),
    (76, 494, 150, 70, "Memory", "who, what, where", CREAM, False),
    (366, 494, 150, 70, "Mask", "the game's rules", CREAM, False),
    (600, 494, 150, 70, "Skills", "craft, mine, build", CREAM, False)]
SMALL = [  # (x, y, text, anchor): what each part of the network is
    (146, 416, "not pixels", "middle"), (345, 416, "3 convolutions, tile map", "middle"),
    (469, 432, "384: what it sees", "middle"), (530, 208, "THE BODY: acts", "start"),
    (530, 324, "THE CRITIC: teaches it", "start"), (660, 416, "dashed: only while it learns", "middle")]
ARROWS = [  # (points, label, label x, label y, anchor, both ends, dashed)
    ([(151, 128), (151, 214)], "the goal", 159, 166, "start", False, False),
    ([(226, 88), (366, 88)], "a home", 296, 80, "middle", False, False),
    ([(200, 128), (200, 141), (731, 141), (731, 128)], "a line to say", 300, 137, "middle", False, False),
    ([(806, 88), (888, 88), (888, 640), (856, 640)], "words", 899, 360, "up", False, False),
    ([(516, 108), (527, 108), (527, 170), (870, 170), (870, 529), (750, 529)], "the drawing", 715, 164, "middle", False, False),
    ([(76, 529), (20, 529), (20, 88), (76, 88)], "reads facts, writes notes", 12, 300, "up", True, False),
    ([(56, 640), (40, 640), (40, 366), (76, 366)], "it sees", 32, 500, "up", False, False),
    ([(216, 250), (226, 250)], "", 0, 0, "start", False, False),
    ([(336, 250), (440, 250)], "", 0, 0, "start", False, False),
    ([(410, 366), (440, 366)], "", 0, 0, "start", False, False),
    ([(460, 250), (488, 250)], "", 0, 0, "start", False, False),
    ([(460, 366), (488, 366)], "", 0, 0, "start", False, True),
    ([(554, 250), (578, 250)], "", 0, 0, "start", False, False),
    ([(554, 366), (578, 366)], "", 0, 0, "start", False, True),
    ([(670, 250), (720, 250)], "", 0, 0, "start", False, False),
    ([(441, 494), (441, 462), (695, 462), (695, 262)], "what is allowed", 560, 456, "middle", False, False),
    ([(756, 286), (756, 450), (675, 450), (675, 494)], "go on with the goal", 769, 368, "up", False, False),
    ([(812, 286), (812, 604)], "acts", 818, 592, "start", False, False),
    ([(675, 564), (675, 604)], "tool calls", 681, 592, "start", False, False),
    ([(151, 604), (151, 564)], "events", 157, 592, "start", False, False)]
RUNS = [  # (band tint, title, lines)
    (LLM_T, "LLM", ["Qwen3 30B (A3B Instruct 2507), 4-bit, served by MLX on the Mac, port 8080; the 4B when under ~20 GB "
                    "is free", "temperature 0.7; answers in JSON",
                    "the planner thinks every 20 s, or at once when spoken to, asked, hit or given something; it reads "
                    "its memory as text, and writes to it: its aims, its allies, what it was told, notes of its own",
                    "a mixture of experts: in each of its 48 layers, a router wakes 8 of 128 small expert networks for "
                    "each word, so 3B of its 30B numbers work at once; they specialised by themselves while it was trained, "
                    "on kinds of text, not on game skills",
                    "not trained by us: it is told the facts, and answers"]),
    (RL_T, "RL", ["in: the land, 21 x 21 tiles round it, never pixels: each tile one code of 69 (grass, tree, stone, water, a "
                  "person ...) learned as 12 numbers, + its height; itself, 688 numbers (health, hunger, the "
                  "hour, its pack, the 3 nearest beings, its last act, the goal, a few flags of its memory)",
                  "the eyes: 3 convolutions (32, 64, 64) for the land, 128 for itself: 384 numbers in all",
                  "the split: the body, 256 then 218 act scores, those the game would refuse masked, one drawn by "
                  "its score (the likelier, the more often); the critic, 256 then 1",
                  "trained with PPO (PyTorch, sb3-contrib MaskablePPO) in the game's simulator: 3 worlds at once, 512 "
                  "steps each an update, batch 1024, 4 epochs, gamma 0.995, GAE 0.95, lr 3e-4, entropy 0.01",
                  "plays as plain numpy weights (4.9 MB, no PyTorch, no critic): a decision when its last act ends, at "
                  "once when hurt, else after 5 s"]),
    (CODE_T, "CODE", ["Python, no learning: the skills read the game's own recipes and rules; the memory is read from the "
                      "game's events; the mask from what it sees",
                      "a skill is one act of the body, run to its end: a recipe down to the land, a mine to the ore, a "
                      "house cell by cell"]),
    (GAME_T, "GAME", ["live: the Nexel Worlds server (port 7777), played through its agent API, the same tools a player "
                      "has (step, dig, place, craft, say ...)",
                      "training: the same game's simulator, in-process, many worlds at once"])]


def _text(x, y, s, size=13, anchor="middle", fill=INK, extra=""):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{fill}" {FONT}{extra}>{html.escape(s)}</text>'


def _px_box(x, y, w, h, fill, dashed=False):
    dash = ' stroke-dasharray="8 6"' if dashed else ""
    return (f'<rect x="{x + 6}" y="{y + 6}" width="{w}" height="{h}" fill="{INK}"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{INK}" stroke-width="4"{dash}/>')


def _head(a, b):
    (x0, y0), (x1, y1) = a, b
    dx, dy = (x1 > x0) - (x1 < x0), (y1 > y0) - (y1 < y0)
    pts = [(x1, y1), (x1 - 10 * dx - 8 * dy, y1 - 10 * dy - 8 * dx), (x1 - 10 * dx + 8 * dy, y1 - 10 * dy + 8 * dx)]
    return f'<polygon points="{" ".join(f"{x},{y}" for x, y in pts)}" fill="{INK}"/>'


def _arrow(pts, both, dashed):
    dash = ' stroke-dasharray="8 6"' if dashed else ""
    return (f'<polyline points="{" ".join(f"{x},{y}" for x, y in pts)}" fill="none" stroke="{INK}" stroke-width="4"'
            f' stroke-linejoin="miter"{dash}/>' + _head(pts[-2], pts[-1]) + (_head(pts[1], pts[0]) if both else ""))


def _eyes():
    """The land's way through the eyes: a tile grid, its 12 numbers a tile, then three convolutions, each smaller and
    deeper (stacks of number maps, a square a tile: not screen pixels), and the 384 numbers they join into (a tall bar: the one trunk both heads read)."""
    out = [f'<rect x="{226 + 5 * k}" y="{330 + 5 * k}" width="44" height="44" fill="{RL_T}" stroke="{INK}" stroke-width="3"/>'
           for k in range(4)]
    for i, (x, s, n) in enumerate(((290, 40, 3), (346, 30, 4), (394, 20, 5))):
        out += [f'<rect x="{x + 3 * k}" y="{344 + 3 * k}" width="{s}" height="{s}" fill="{RL_T}" stroke="{INK}" stroke-width="3"/>'
                for k in range(n)]
        out.append(_text(x + s // 2 + 3, 330, ("32", "64", "64")[i], 12))
    out.append(_text(254, 324, "12 a tile", 12))
    out.append(f'<rect x="{440 + 6}" y="{214 + 6}" width="20" height="188" fill="{INK}"/>'
               f'<rect x="440" y="214" width="20" height="188" fill="{CREAM}" stroke="{INK}" stroke-width="4"/>')
    return "".join(out)


LIT = {5, 18, 30, 47, 61, 83, 99, 122}   # (8 of the 128, as a router might wake them for one word)


def _experts():
    """The language model is a mixture of experts: in each of its layers 128 small networks, 8 woken a word."""
    cells = "".join(f'<rect x="{541 + 6 * (i % 16)}" y="{54 + 6 * (i // 16)}" width="5" height="5" '
                    f'fill="{INK if i in LIT else LLM_T}"/>' for i in range(128))
    return (f'<rect x="537" y="50" width="104" height="56" fill="{CREAM}" stroke="{INK}" stroke-width="3"/>{cells}'
            + _text(589, 121, "8 of 128 experts", 11))


def brain_svg() -> str:
    out = [f'<rect x="56" y="{y0}" width="800" height="{y1 - y0}" fill="{t}" stroke="{INK}" stroke-width="4"/>'
           for y0, y1, t, _ in BANDS]
    out.append(_text(456, 652, "Nexel Worlds: the live server, or its simulator while it learns", 16))
    out.append(_eyes() + _experts())
    out += [_arrow(pts, both, dashed) + (_text(lx, ly, label, 13, "middle", extra=f' transform="rotate(-90 {lx} {ly})"')
                                         if anchor == "up" else _text(lx, ly, label, 13, anchor) if label else "")
            for pts, label, lx, ly, anchor, both, dashed in ARROWS]
    for x, y, w, h, name, what, fill, dashed in BOXES:
        out.append(_px_box(x, y, w, h, fill, dashed) + _text(x + w // 2, y + (h // 2 + 6 if not what else h // 2 - 4), name, 18)
                   + (_text(x + w // 2, y + h // 2 + 20, what, 12) if what else ""))
    out += [_text(x, y, s, 12, a) for x, y, s, a in SMALL]
    out += [f'<rect x="56" y="{y0 - 14}" width="{len(label) * 9 + 18}" height="24" fill="{INK}"/>'
            + _text(65, y0 + 3, label, 15, "start", CREAM) for y0, _, _, label in BANDS]   # (over what crosses an edge)
    return ('<svg class="brain" viewBox="0 0 910 690" shape-rendering="crispEdges" role="img" '
            'aria-label="The AI player\'s parts: a language model, a learned network split in two, written code, the game">'
            + "".join(out) + "</svg>")


def brain_section() -> str:
    cards = "".join(f'<div class="part"><div class="part-head"><span class="badge" style="background:{t}"></span>'
                    f'<b>{n} runs on</b></div>' + "".join(f'<p class="small">{html.escape(s)}</p>' for s in lines)
                    + "</div>" for t, n, lines in RUNS)
    return ('<section class="panel paper" id="brain"><h2>How it thinks</h2>'
            '<p>Three kinds of parts, each doing what it is best at. A <b>language model</b> (LLM) thinks in words: '
            'what to do next, what to say, how its home looks; it reads its memory and writes to it. One small '
            '<b>neural network</b>, learned by playing (reinforcement learning, RL), picks each moment\'s act from what '
            'it sees: its eyes turn the land and itself into 384 numbers, and there it splits in two - the body, '
            'which acts, and the critic, which only judges how well things go, to teach the body while it learns. '
            '<b>Written code</b> remembers, knows the rules, and knows the how of a task.</p>'
            f'<figure class="brain-fig">{brain_svg()}<figcaption>A moment: the eyes see, the body scores its 218 acts, '
            'the mask strikes out what the game would refuse, and one is drawn by its score, the likelier the more often - often "go on with the goal" '
            'the planner set, which a skill carries out through the game\'s tools; the memory keeps what happened, and '
            'the planner reads it next time it thinks.</figcaption></figure>'
            f'<div class="parts">{cards}</div></section>')
