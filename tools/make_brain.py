"""The AI player as a brain (research/progress.html "How it thinks"): one region a part of it, as it is built in
nexel-agent - a language model that plans and talks, one learned network that sees and acts (it splits in two only at
its end: the action, and how well things go), written skills that carry an action out, and a memory. Drawn, not
measured: the facts on the cards are the agent's own (rl/net.py, rl/mind.py, rl/pursue.py ...)."""

import html

INK, PAPER = "#5b3f36", "#f3dfba"
# (key, colour, kind, name, in plain words, what it is)
PARTS = [
    ("1", "#e8a87c", "language model", "The planner",
     "Decides what it wants next: wood for a house, help for a friend, back home at dusk.",
     "A local language model (Qwen3 30B) reads what is happening to it every 20 s, or at once when it is spoken to, "
     "asked, hit or given something, and answers with the next goal, who with, and its aims."),
    ("2", "#f2c879", "language model", "The voice",
     "Talks: answers what is said to it, asks, greets, at the pace of a chat.",
     "The same model in a lane of its own, so a reply never waits behind a thought; every line it says goes through it."),
    ("3", "#c9a0dc", "language model", "The architect",
     "Draws its home before building it, and draws again what did not work.",
     "The model draws the home as a grid of tiles; the judge stamps it in a blank world and tells what fails, a few "
     "rounds, the best drawing kept."),
    ("4", "#8cc0de", "learned", "The eyes",
     "Sees the land around it, what it carries, how it feels.",
     "21 x 21 tiles, each turned into 12 numbers, with the heights, through three convolution layers (32, 64, 64); its "
     "body and pack, 688 numbers, through 128; together 384 numbers, what it sees now."),
    ("5", "#7fbf7f", "learned", "The body",
     "Picks what to do this moment: walk, dig, eat, run, fight back, or carry on with the goal.",
     "From the 384 numbers, 256 then one of 218 actions; those the game would refuse at once are masked out. Trained by "
     "trial and error (PPO) in the game's simulator."),
    ("6", "#5f9e6e", "learned", "The critic",
     "A gut feeling of how well things are going. Used only to teach the body.",
     "The one place the network splits: from the same 384 numbers, 256 then one number, the value of the moment. It "
     "only serves the training; playing, the body alone acts."),
    ("7", "#e3b5a4", "written code", "The memory",
     "Remembers who spoke, who gave, who hit it; its home, its chest, where it died.",
     "Read from the game's events: people and what passed between them, what it laid, dug or was refused, its home, "
     "its stored things, its pile. The body sees a few flags of it; the planner reads it as text."),
    ("8", "#b5c99a", "written code", "The skills",
     "Knows how: gather, craft, mine, build, sleep, store, get its things back.",
     "One action of the body (pursue, build) runs a skill to its end: the steps read from the game's own recipes and "
     "rules - a recipe's chain down to the land, a mine to the ore, a house cell by cell."),
]

OUTLINE = ("M 112 250 C 92 170 150 88 255 66 C 330 38 440 36 512 66 C 592 96 650 152 658 232 C 666 292 634 334 584 348 "
           "C 540 360 502 352 470 356 C 430 362 398 382 358 380 C 298 378 266 352 226 347 C 166 342 120 312 112 250 Z")
REGIONS = {                                  # (clipped to the outline; front of the head to the left)
    "1": "M0 0 L300 0 L268 250 L0 300 Z", "2": "M0 300 L268 250 L330 470 L0 470 Z",
    "5": "M300 0 L372 0 L342 258 L268 250 Z", "6": "M372 0 L404 0 L372 262 L342 258 Z",
    "3": "M404 0 L560 0 L520 240 L372 262 Z", "4": "M560 0 L760 0 L760 470 L520 240 Z",
    "7": "M268 250 L372 262 L520 240 L760 470 L330 470 Z",
}
SPOTS = {"1": (190, 165), "2": (196, 300), "5": (318, 150), "6": (372, 120), "3": (458, 140), "4": (598, 230),
         "7": (430, 318), "8": (566, 372)}
SULCI = ["M 170 120 C 200 150 190 190 220 210", "M 230 90 C 250 130 240 170 262 200", "M 440 70 C 430 110 470 150 450 200",
         "M 520 90 C 500 130 540 160 520 205", "M 600 150 C 580 180 620 210 600 250", "M 300 320 C 340 300 380 330 420 310",
         "M 160 250 C 190 240 210 270 240 255"]


def brain_svg() -> str:
    col, name = {k: c for k, c, *_ in PARTS}, {k: n for k, _, _, n, *_ in PARTS}
    regions = "".join(f'<path d="{d}" fill="{col[k]}" clip-path="url(#brainclip)"><title>{html.escape(name[k])}</title></path>'
                      for k, d in REGIONS.items())
    sulci = "".join(f'<path d="{d}" fill="none" stroke="{INK}" stroke-opacity=".28" stroke-width="3" stroke-linecap="round"/>'
                    for d in SULCI)
    spots = "".join(f'<circle cx="{x}" cy="{y}" r="17" fill="{PAPER}" stroke="{INK}" stroke-width="3"/>'
                    f'<text x="{x}" y="{y + 1}" text-anchor="middle" dominant-baseline="central" font-size="20" fill="{INK}" '
                    f'font-family="SproutPixel, monospace">{k}</text>'
                    + (f'<text x="{x}" y="{y + 36}" text-anchor="middle" font-size="16" fill="{INK}" '
                       f'font-family="SproutPixel, monospace">{name[k].split()[-1]}</text>' if k != "6" else "")
                    for k, (x, y) in SPOTS.items())
    split = (f'<path d="M 357 40 L 357 18 M 345 26 L 357 14 L 369 26" fill="none" stroke="{INK}" stroke-width="3"/>'
             f'<text x="357" y="2" text-anchor="middle" font-size="15" fill="{INK}" font-family="SproutPixel, monospace">'
             'the network splits here: the body (5) and its critic (6)</text>')
    world = (f'<path d="M 476 358 C 480 392 470 420 482 452" fill="none" stroke="{INK}" stroke-width="16" stroke-linecap="round"/>'
             f'<text x="462" y="438" text-anchor="end" font-size="15" fill="{INK}" font-family="SproutPixel, monospace">'
             f'to the world:<tspan x="462" dy="20">what it sees comes in,</tspan><tspan x="462" dy="20">its actions go out</tspan></text>')
    return (f'<svg class="brain" viewBox="0 -24 760 520" role="img" aria-label="The AI player drawn as a brain, one region a part">'
            f'<defs><clipPath id="brainclip"><path d="{OUTLINE}"/></clipPath></defs>{world}'
            f'<ellipse cx="566" cy="384" rx="74" ry="42" fill="{col["8"]}" stroke="{INK}" stroke-width="4"/>'
            + "".join(f'<path d="M {500 + 14 * k} 360 C {510 + 14 * k} 380 {505 + 14 * k} 400 {515 + 14 * k} 418" fill="none" '
                      f'stroke="{INK}" stroke-opacity=".28" stroke-width="2.5"/>' for k in range(7))
            + f'{regions}{sulci}<path d="{OUTLINE}" fill="none" stroke="{INK}" stroke-width="5"/>{split}{spots}</svg>')


KIND = {"language model": "thinks in words", "learned": "learned by playing", "written code": "written by hand"}


def brain_section() -> str:
    cards = "".join(
        f'<div class="part"><div class="part-head"><span class="badge" style="background:{c}">{k}</span>'
        f'<b>{html.escape(n)}</b><span class="tag">{KIND[kind]}</span></div><p>{html.escape(plain)}</p>'
        f'<p class="small">{html.escape(tech)}</p></div>' for k, c, kind, n, plain, tech in PARTS)
    return (f'<section class="panel paper" id="brain"><h2>How it thinks</h2>'
            '<p>The AI player is not one network that grew its own parts: it is built of a few, each doing one thing, as '
            'regions of a brain do. The <b>learned</b> part (the eyes, the body and its critic) is one small neural '
            'network, trained by playing millions of moments in the game\'s simulator; it splits in two only at its end. '
            'Around it, a language model thinks in words, and written code remembers and knows the how of a task.</p>'
            f'<figure class="brain-fig">{brain_svg()}<figcaption>A moment: the eyes (4) see, the body (5) picks an action - '
            'often "go on with the goal" the planner (1) set, which a skill (8) carries out; the memory (7) keeps what '
            'happened, for the planner to read next time.</figcaption></figure>'
            f'<div class="parts">{cards}</div></section>')
