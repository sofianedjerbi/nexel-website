"""How the AI player thinks (research/progress.html): its parts as pixel boxes in four bands - what is a language
model (LLM), what is learned (RL), what is written code, and the game under them - with what passes between them, and
what each runs on. The facts are nexel-agent's own (rl/voice.py, rl/mind.py, rl/net.py, rl/train.py, rl/live.py)."""

import html

INK, CREAM = "#5b3f36", "#fff6e2"
FONT = 'font-family="SproutPixel, monospace"'
BANDS = [  # (y0, y1, tint, label)
    (24, 162, "#f6d3b8", "LLM - a language model"), (196, 332, "#cfe6cf", "RL - a network that learned by playing"),
    (366, 482, "#e9dcc4", "CODE - written by hand"), (512, 584, "#c8dcea", "THE GAME")]
COLS = (76, 306, 536)                    # x of each column's box, 150 wide
ROWS = (52, 222, 392)                    # y of each band's boxes, 88 high
BOXES = [  # (col, row, name, what it does, dashed)
    (1, 0, "Planner", "picks the next goal", False), (0, 0, "Voice", "talks", False),
    (2, 0, "Architect", "draws its home", False),
    (0, 1, "Eyes", "21x21 tiles, its pack", False), (1, 1, "Body", "one of 218 acts", False),
    (2, 1, "Critic", "how well it goes", True),
    (0, 2, "Memory", "who, what, where", False), (1, 2, "Mask", "the game's rules", False),
    (2, 2, "Skills", "craft, mine, build", False)]
ARROWS = [  # (points, label, label x, label y, anchor, dashed)
    ([(56, 530), (40, 530), (40, 266), (76, 266)], "what it sees", 46, 346, "start", False),
    ([(76, 96), (20, 96), (20, 556), (56, 556)], "words", 26, 177, "start", False),
    ([(306, 96), (226, 96)], "a line", 266, 86, "middle", False),
    ([(456, 96), (536, 96)], "a home", 496, 86, "middle", False),
    ([(381, 140), (381, 222)], "goal", 389, 177, "start", False),
    ([(226, 266), (306, 266)], "", 0, 0, "start", False),
    ([(456, 266), (536, 266)], "training", 496, 256, "middle", True),
    ([(381, 392), (381, 310)], "allowed", 374, 356, "end", False),
    ([(430, 310), (430, 350), (611, 350), (611, 392)], "go on with the goal", 504, 343, "start", False),
    ([(456, 290), (496, 290), (496, 512)], "acts", 502, 503, "start", False),
    ([(611, 482), (611, 512)], "tool calls", 617, 503, "start", False),
    ([(151, 512), (151, 482)], "events", 157, 503, "start", False),
    ([(226, 431), (266, 431), (266, 120), (306, 120)], "facts", 272, 177, "start", False),
    ([(686, 96), (726, 96), (726, 431), (686, 431)], "", 0, 0, "start", False)]
RUNS = [  # (band tint, title, lines)
    ("#f6d3b8", "LLM", ["Qwen3 30B (A3B Instruct 2507), 4-bit, served by MLX on the Mac, port 8080; the 4B when under "
                        "~20 GB is free", "temperature 0.7; answers in JSON",
                        "the planner thinks every 20 s, or at once when spoken to, asked, hit or given something",
                        "not trained by us: it is told the facts as text, and answers"]),
    ("#cfe6cf", "RL", ["eyes: each tile as 12 numbers + its height, 3 convolutions (32, 64, 64); body and pack, 688 "
                       "numbers, through 128; 384 numbers in all",
                       "body: 256, then one of 218 acts, those the game would refuse masked; critic: 256, then 1",
                       "trained with PPO (PyTorch, sb3-contrib MaskablePPO) in the game's simulator: 3 worlds at once, "
                       "512 steps each an update, batch 1024, 4 epochs, gamma 0.995, GAE 0.95, lr 3e-4, entropy 0.01",
                       "plays as plain numpy weights (4.9 MB, no PyTorch): a decision when its last act ends, at once "
                       "when hurt, else after 5 s"]),
    ("#e9dcc4", "CODE", ["Python, no learning: the skills read the game's own recipes and rules; the memory is read from "
                         "the game's events; the mask from what it sees",
                         "a skill is one act of the body, run to its end: a recipe down to the land, a mine to the ore, "
                         "a house cell by cell"]),
    ("#c8dcea", "GAME", ["live: the Nexel Worlds server (port 7777), played through its agent API, the same tools a "
                         "player has (step, dig, place, craft, say ...)",
                         "training: the same game's simulator, in-process, many worlds at once"])]


def _px_box(x, y, w, h, fill, dashed=False):
    dash = ' stroke-dasharray="8 6"' if dashed else ""
    return (f'<rect x="{x + 6}" y="{y + 6}" width="{w}" height="{h}" fill="{INK}"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{INK}" stroke-width="4"{dash}/>')


def _arrow(pts, dashed):
    (x0, y0), (x1, y1) = pts[-2], pts[-1]
    dx, dy = (x1 > x0) - (x1 < x0), (y1 > y0) - (y1 < y0)
    head = [(x1, y1), (x1 - 10 * dx - 8 * dy, y1 - 10 * dy - 8 * dx), (x1 - 10 * dx + 8 * dy, y1 - 10 * dy + 8 * dx)]
    dash = ' stroke-dasharray="8 6"' if dashed else ""
    return (f'<polyline points="{" ".join(f"{x},{y}" for x, y in pts)}" fill="none" stroke="{INK}" stroke-width="4"'
            f' stroke-linejoin="miter"{dash}/><polygon points="{" ".join(f"{x},{y}" for x, y in head)}" fill="{INK}"/>')


def brain_svg() -> str:
    out = [f'<rect x="56" y="{y0}" width="650" height="{y1 - y0}" fill="{tint}" stroke="{INK}" stroke-width="4"/>'
           for y0, y1, tint, _ in BANDS]
    tags = "".join(f'<rect x="56" y="{y0 - 14}" width="{len(label) * 9 + 18}" height="24" fill="{INK}"/>'
                   f'<text x="65" y="{y0 + 3}" font-size="15" fill="{CREAM}" {FONT}>{html.escape(label)}</text>'
                   for y0, _, _, label in BANDS)       # (over the arrows that cross a band's edge)
    out.append(f'<text x="381" y="560" text-anchor="middle" font-size="16" fill="{INK}" {FONT}>Nexel Worlds: the live '
               'server, or its simulator while training</text>')
    for pts, label, lx, ly, anchor, dashed in ARROWS:
        out.append(_arrow(pts, dashed))
        if label:
            out.append(f'<text x="{lx}" y="{ly}" text-anchor="{anchor}" font-size="13" fill="{INK}" {FONT}>{label}</text>')
    out.append(tags)
    out.append(f'<text x="746" y="264" text-anchor="middle" font-size="13" fill="{INK}" {FONT} '
               'transform="rotate(90 746 264)">the drawing</text>')
    for c, r, name, what, dashed in BOXES:
        x, y = COLS[c], ROWS[r]
        out.append(_px_box(x, y, 150, 88, CREAM, dashed)
                   + f'<text x="{x + 75}" y="{y + 38}" text-anchor="middle" font-size="20" fill="{INK}" {FONT}>{name}</text>'
                   + f'<text x="{x + 75}" y="{y + 64}" text-anchor="middle" font-size="12" fill="{INK}" {FONT}>'
                     f'{html.escape(what)}</text>')
    return ('<svg class="brain" viewBox="0 0 770 600" shape-rendering="crispEdges" role="img" '
            'aria-label="The AI player\'s parts: a language model, a learned network, written code, and the game">'
            + "".join(out) + "</svg>")


def brain_section() -> str:
    cards = "".join(f'<div class="part"><div class="part-head"><span class="badge" style="background:{t}"></span>'
                    f'<b>{n} runs on</b></div>' + "".join(f'<p class="small">{html.escape(s)}</p>' for s in lines)
                    + "</div>" for t, n, lines in RUNS)
    return ('<section class="panel paper" id="brain"><h2>How it thinks</h2>'
            '<p>Three kinds of parts, each doing what it is best at. A <b>language model</b> (LLM) thinks in words: '
            'what to do next, what to say, how its home looks. A small <b>neural network</b> learned by playing '
            '(reinforcement learning, RL) picks each moment\'s act from what it sees. <b>Written code</b> remembers '
            'and knows the how of a task. The network has one split, at its end: the body that acts, and a critic '
            'that only helps it learn (dashed: it is not there when it plays).</p>'
            f'<figure class="brain-fig">{brain_svg()}<figcaption>A moment: the eyes see, the body picks an act - often '
            '"go on with the goal" the planner set, which a skill carries out through the game\'s tools; the memory '
            'keeps what happened, and the planner reads it next time it thinks.</figcaption></figure>'
            f'<div class="parts">{cards}</div></section>')
