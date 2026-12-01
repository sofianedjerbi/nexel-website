"""research/progress.html: what the AI player can do, as measured, and how far it is from playing like a player.

    python3 tools/make_progress.py          (also run by tools/make_site.py)

The source is research/data/progress.json: nexel-agent's tools/scenarios.py run on held-out seeds (each skill a fixed
scenario in the game's simulator; success share, Wilson 95% interval, median decisions), with the date and the
commits it ran on. The catalogue below is the list of what a player does (nexel-agent#135), each behaviour at a
level; a behaviour's percentage is computed from its level and its scenarios, never typed in (SCORE explains it)."""

import html
import json

from make_brain import brain_section
from make_site import ROOT, SITE, page

DATA = ROOT / "research" / "data" / "progress.json"
MISSING, PARTLY, BUILT, MEASURED = 0, 1, 2, 3
LEVEL = {MISSING: "missing", PARTLY: "partly there", BUILT: "built, not yet measured", MEASURED: "measured in the simulator"}

# (category, behaviour, level, scenarios measuring it, seen working in a live game, what is there or lacks)
CATALOGUE = [
    ("Gathering and making", "Gathers wood, stone, fibre and berries", MEASURED,
     ["gather wood", "gather stone", "gather fiber", "gather berries"], True, "the gather skill; live since trial 4"),
    ("Gathering and making", "Crafts its tools, a workbench, a bed, a door", MEASURED,
     ["craft workbench", "craft axe", "craft bed", "craft door"], True, "recipes read from the game, down to the land"),
    ("Gathering and making", "Mines: a stairway into the stone, tunnels, the ore that shows", MEASURED,
     ["mine coal"], False, "coal, copper and iron (#131); gold and titanium lie 30 to 60 layers down, not yet tried"),
    ("Gathering and making", "Gets back out of its own mine", MEASURED, ["climb out of its mine"], False,
     "the walk up its stairs, or steps cut up when its tunnel is cut"),
    ("Home and base", "Builds a home it designed: walls, door, floor, a roof of mixed materials", MEASURED,
     ["build house from nothing"], True, "trials 13 and 14: houses judged 6/6 and 8/8; the trial of 2026-11-30 (main "
     "91439f4): 0 of 6, 1041 placements refused (nexel-agent#197)"),
    ("Home and base", "Lights its home with torches; the campfire outside by the door", MEASURED,
     ["lit house from nothing"], False, "torch hung on the wall beside it (nexel-worlds#431)"),
    ("Home and base", "Sleeps in its bed, so it wakes there after dying", MEASURED, ["sleep in its bed"], False, ""),
    ("Home and base", "Keeps its things in its chest, takes them back to build", MEASURED, ["store in its chest"], False,
     "what it stored is forgotten when a live session restarts"),
    ("Home and base", "Goes back to its home (at dusk, or when told)", BUILT, [], False,
     "the planner's goal \"home\"; when to go is its call"),
    ("Home and base", "Grows its base: a garden, a yard, a second building beside", BUILT, [], True,
     "drawn and laid when the planner asks; never on its own"),
    ("Home and base", "Repairs what was broken", PARTLY, [], False, "relays a missing piece while its build is open"),
    ("Home and base", "Moves its base when the place is bad", MISSING, [], False, ""),
    ("Home and base", "Marks its home: a sign, a mailbox", MISSING, [], False, ""),
    ("Survival", "Goes back for its things after dying", MEASURED, ["take back its pile"], False, ""),
    ("Survival", "Avoids danger it cannot win", PARTLY, [], True, "the learned body flees when hurt; no planning. "
     "The shipped body (r73) does worse at avoid goals in the simulator: 47% to 23% (nexel-agent#199)"),
    ("Survival", "Keeps food stocked, cooks meat", PARTLY, [], True,
     "eats what it carries; cooking is built (a campfire with fuel, nexel-agent#196), never seen live"),
    ("Gear and progression", "Smelts ore into ingots", MEASURED, ["smelt copper ingot"], False,
     "in a furnace it makes and sets down: the ore and coal or wood put in, the ingot taken out once made (#196)"),
    ("Gear and progression", "Climbs the gear ladder: copper, iron, titanium tools", MEASURED,
     ["craft copper pickaxe", "craft iron sword"], False, "copper and iron, from an empty pack; titanium not yet"),
    ("Gear and progression", "Makes and wears armour", MEASURED, ["craft copper helmet"], False,
     "makes it from what it mined; wearing is the learned body's own act, the best piece first"),
    ("Getting around", "Cuts steps up a cliff, out of a pit", BUILT, [], False, "climbs out of hollows (#117)"),
    ("Getting around", "Bridges water and gaps", MISSING, [], False, ""),
    ("Getting around", "Takes a boat across the water", MISSING, [], False, ""),
    ("Getting around", "Lays paths between the places it goes", MISSING, [], False, ""),
    ("Talking and playing with people", "Answers every message, at once, on topic", PARTLY, [], True,
     "answers in about 2 s (heard to sent, median); 7 of 11 lines answered in 30 s, some off topic"),
    ("Talking and playing with people", "Gives and asks; trades", BUILT, [], True,
     "trial of 2026-11-30: gave 7, met 3 of the 5 asks it could"),
    ("Talking and playing with people", "Reacts when hit: asks why, hits back, keeps away", PARTLY, [], False,
     "hits back (since 2026-11-23) and can set an avoid goal; never asks why. Its one live fight (2026-11-30) was one "
     "it began, and it killed the visitor"),
    ("Talking and playing with people", "Takes up what others propose, as a shared goal", PARTLY, [], False,
     "goals set aside and taken up again (agenda); proposals not read as goals"),
    ("Talking and playing with people", "Follows a friend, works beside them", PARTLY, [], False, "stays with a person"),
    ("Talking and playing with people", "Is curious about people, shows off its builds", MISSING, [], False, ""),
    ("Talking and playing with people", "Leaves messages: signs, mail", MISSING, [], False, ""),
    ("Curiosity and animals", "Explores, looks far from high ground", MISSING, [], False, ""),
    ("Curiosity and animals", "Notices new things and goes to look", MISSING, [], False, ""),
    ("Curiosity and animals", "Tends its farm: waters, harvests, replants", PARTLY, [], False, "a garden laid and sown once"),
    ("Curiosity and animals", "Pens, feeds, milks and names animals", MISSING, [], False, ""),
    ("Curiosity and animals", "Hunts for meat and hide", PARTLY, [], True, "the learned body hits animals, not for a purpose"),
    ("Fighting", "Fights with its best weapon, armoured", PARTLY, [], True, "fists or a spear; no armour"),
    ("Fighting", "Defends a friend; prepares for a boss with others", MISSING, [], False, ""),
    ("Purpose", "Sets its own goals and chains them", PARTLY, [], True,
     "a goal each thought (96 in 30 min), aims kept, gather then craft chained live; its home stayed 0 of 6"),
    ("Purpose", "Feels progress: the next tier, a bigger house", MISSING, [], False, ""),
]
POINTS = {MISSING: 0, PARTLY: 15, BUILT: 30}
SCORE = """Each behaviour is at one level, and its percentage is computed from it:
<table class="pt"><tr><th>level</th><th>percentage</th><th>what it means</th></tr>
<tr><td>missing</td><td>0</td><td>no part of it is there</td></tr>
<tr><td>partly there</td><td>15</td><td>some of it exists, no skill does the whole of it</td></tr>
<tr><td>built</td><td>30</td><td>a skill does it, unit-tested, but it is not yet measured from start to end</td></tr>
<tr><td>measured</td><td>30 + 50 &times; L</td><td>its scenarios run on held-out seeds; L is the lower end of the 95% Wilson
interval of the success share, of its weakest scenario when it takes several (it needs all of them; the lowest of the
lower ends is itself a 95% lower bound of the weakest true share, the one scenario that holds it being under its own
end 5% of the time): 20 of 20 gives
L = 0.84, not 1, so a perfect run on 20 seeds reads 72, and only more seeds raise it (50 of 50: L = 0.93)</td></tr>
<tr><td>seen live</td><td>+ 20</td><td>on top of its level, once it has been seen working in a live game (a trial's logs).
This one is a judgement, not a measure: one trial can earn it. It is shown apart so it can be discounted</td></tr></table>
<p>The points (0, 15, 30, 50, 20) are a convention, chosen so that a skill measured with no doubt left and seen live
reads 100 and one that does not exist reads 0; they are stated so that anyone can weigh them otherwise. A category is
the mean of its behaviours; the whole is the mean of the categories, each counted once. 100 would be a
behaviour measured with no doubt left and seen live. The percentages say how far the player is from doing what a player
does, not how good each skill is: a skill's own number is its success share, shown beside it with its interval.</p>"""


def results():
    return json.loads(DATA.read_text())


GEN_28 = 18.0                 # the 2026-11-28 generation, as this page scored it then (its rows are in git: a314d4e)
GEN_29M = 27.0                # the 2026-11-29 morning generation, as this page scored it then (nexel-agent 53c1e4d)
GEN_30M = 31.9                # the 2026-11-30 morning generation, as this page scored it then (nexel-agent 307b104; rows: 4ad47d4)
BLUE = "#3f6fa6"
# The previous generation, scored by the same rules: the agent of 2026-11-29 afternoon (nexel-agent 220e93e, the gear
# ladder), its own run of the held-out seeds 2000 to 2019 (research/data/progress_before.json); its levels are now's.
BEFORE = {"date": "2026-11-29, afternoon", "label": "the gear ladder", "levels": {}}


def before_results():
    """This morning's run, as progress.json's results."""
    return json.loads((ROOT / "research" / "data" / "progress_before.json").read_text())


def scores(r, levels=None, point=False):
    """{category: its progress}, the whole (each category once), and [(cat, name, level, measures, live, note, %)]."""
    levels = levels or {}
    rows = []
    for cat, name, lvl, names, live, note in CATALOGUE:
        lvl, names = levels.get(name, (lvl, names))
        ms = measured(r, names)
        rows.append((cat, name, lvl, ms, live, note, score(lvl, ms, live, point)))
    cats = list(dict.fromkeys(c for c, *_ in CATALOGUE))
    by_cat = {c: sum(s[-1] for s in rows if s[0] == c) / sum(s[0] == c for s in rows) for c in cats}
    return by_cat, sum(by_cat.values()) / len(by_cat), rows


def measured(r, names):
    """[(name, success, of, lo, hi, median)] for the scenarios that ran (the project or the skills controller)."""
    out = []
    for n in names:
        c = r["results"].get(n)
        if not c:
            continue
        s = c.get("project") or c.get("skills")
        out.append((n, s["success"], s["of"], *s["wilson95"], s.get("median_decisions")))
    return out


def score(level, rows, live, point=False):
    """point: the observed share k/n in place of its lower bound (the same score, read at what was seen)."""
    at = (lambda r: r[1] / r[2]) if point else (lambda r: r[3])
    base = 30 + 50 * min(at(r) for r in rows) if level == MEASURED and rows else POINTS.get(level, 30)   # (all its
    #   scenarios are needed: the weakest one's lower bound, not their mean - a mean of lower bounds bounds nothing)
    return min(100.0, base + (20 if live else 0))


INK, INK2, PAPER, SHADE, GREEN, GREEN_DK = "#5b3f36", "#8a6a55", "#f3dfba", "#d9bd95", "#6aa66f", "#3f7a4f"
SHORT = {"Gathering and making": "Gathering", "Home and base": "Home", "Gear and progression": "Gear",
         "Getting around": "Travel", "Talking and playing with people": "Social", "Curiosity and animals": "Curiosity"}


def ring(p, size=150, stroke=16, label=True, prev=None):
    """A gauge: a ring filled to p percent, the number in its middle."""
    import math
    r = (size - stroke) / 2 - 2                           # (in by its border's width: drawn on the edge, it was cut square)
    c = 2 * math.pi * r
    num = (f'<text x="50%" y="50%" text-anchor="middle" dominant-baseline="central" font-size="{size // 4}" '
           f'fill="{INK}" font-family="SproutPixel, monospace">{p:.0f}%</text>') if label else ""
    return (f'<svg class="ring" width="{size}" height="{size}" viewBox="0 0 {size} {size}" role="img" aria-label="{p:.0f}%">'
            f'<circle cx="{size / 2}" cy="{size / 2}" r="{r}" fill="none" stroke="{SHADE}" stroke-width="{stroke}"/>'
            f'<circle cx="{size / 2}" cy="{size / 2}" r="{r}" fill="none" stroke="{GREEN}" stroke-width="{stroke}" '
            f'stroke-dasharray="{c * p / 100:.1f} {c:.1f}" transform="rotate(-90 {size / 2} {size / 2})"/>'
            + (f'<circle cx="{size / 2}" cy="{size / 2}" r="{r}" fill="none" stroke="{BLUE}" stroke-width="{max(4, stroke // 3)}" '
               f'stroke-dasharray="{c * prev / 100:.1f} {c:.1f}" transform="rotate(-90 {size / 2} {size / 2})"><title>before: {prev:.0f}%</title></circle>'
               if prev is not None else "") +
            f'<circle cx="{size / 2}" cy="{size / 2}" r="{r + stroke / 2}" fill="none" stroke="{INK}" stroke-width="3"/>'
            f'<circle cx="{size / 2}" cy="{size / 2}" r="{r - stroke / 2}" fill="none" stroke="{INK}" stroke-width="3"/>{num}</svg>')


def radar(by_cat, size=440, pad=130, prev=None):
    """The specs: one axis a category, its progress out from the middle (rings at 25, 50, 75, 100%)."""
    import math
    cats, n, cx, cy, R = list(by_cat), len(by_cat), size / 2 + pad, size / 2, size / 2 - 50
    pt = lambda i, f: (cx + R * f * math.cos(-math.pi / 2 + 2 * math.pi * i / n), cy + R * f * math.sin(-math.pi / 2 + 2 * math.pi * i / n))
    poly = lambda f: " ".join(f"{x:.1f},{y:.1f}" for x, y in (pt(i, f(i)) for i in range(n)))
    grid = "".join(f'<polygon points="{poly(lambda i, k=k: k)}" fill="{PAPER if k == 1 else "none"}" stroke="{SHADE if k < 1 else INK}" '
                   f'stroke-width="{3 if k == 1 else 2}"/>' for k in (1, .75, .5, .25))
    axes = "".join(f'<line x1="{cx}" y1="{cy}" x2="{pt(i, 1)[0]:.1f}" y2="{pt(i, 1)[1]:.1f}" stroke="{SHADE}" stroke-width="2"/>' for i in range(n))
    vals = [by_cat[c] / 100 for c in cats]
    shape = (f'<polygon points="{poly(lambda i: max(vals[i], .02))}" fill="{GREEN}" fill-opacity=".55" stroke="{GREEN_DK}" stroke-width="3"/>'
             + "".join(f'<rect x="{pt(i, max(vals[i], .02))[0] - 5:.1f}" y="{pt(i, max(vals[i], .02))[1] - 5:.1f}" width="10" height="10" '
                       f'fill="{GREEN_DK}" stroke="{INK}" stroke-width="2"/>' for i in range(n)))
    labels = ""
    for i, c in enumerate(cats):
        x, y = pt(i, 1.17)
        anchor = "middle" if abs(x - cx) < 20 else "start" if x > cx else "end"
        labels += (f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" dominant-baseline="central" font-size="15" fill="{INK}" '
                   f'font-family="SproutPixel, monospace">{html.escape(SHORT.get(c, c))}<tspan fill="{INK2}" dx="6">{by_cat[c]:.0f}</tspan></text>')
    ticks = "".join(f'<text x="{cx + 4}" y="{cy - R * k + 2:.1f}" font-size="11" fill="{INK2}" font-family="SproutPixel, monospace">{int(k * 100)}</text>'
                    for k in (.25, .5, .75, 1))
    if prev:                                              # (the previous generation over it, in blue)
        pv = [prev[c] / 100 for c in cats]
        shape += (f'<polygon points="{poly(lambda i: max(pv[i], .02))}" fill="{BLUE}" fill-opacity=".18" stroke="{BLUE}" '
                  f'stroke-width="3" stroke-dasharray="7 5"><title>before</title></polygon>')
    return (f'<svg class="radar" viewBox="0 0 {size + 2 * pad} {size}" role="img" aria-label="progress by category">{grid}{axes}{ticks}'
            f'{shape}{labels}</svg>')


def bar(p):
    return f'<span class="pbar"><span style="width:{p:.0f}%"></span></span><span class="pnum">{p:.0f}%</span>'


def progress():
    r = results()
    seen = scores(r, point=True)[1]                       # (the same, at the shares seen rather than their lower bounds)
    by_cat, overall, scored = scores(r)                   # (each category counts once: a list cut finer in one does not weigh more)
    was_cat, was, _ = scores(before_results(), BEFORE["levels"])
    cats = list(by_cat)
    flat = sum(s[-1] for s in scored) / len(scored)
    counts = {LEVEL[k]: sum(s[2] == k for s in scored) for k in LEVEL}
    lead = "".join(f'<li class="chip l{k}"><b>{counts[LEVEL[k]]}</b> {html.escape(LEVEL[k])}</li>' for k in LEVEL)
    live_n = sum(1 for s in scored if s[4])
    summary = "".join(
        f'<a class="card" href="#{c.lower().replace(" ", "-")}">{ring(by_cat[c], 92, 12, prev=was_cat[c])}<span class="cname">{html.escape(c)}</span>'
        f'<span class="csub">{sum(s[0] == c for s in scored)} behaviours · {sum(s[0] == c and s[2] == MEASURED for s in scored)} measured</span></a>'
        for c in cats)
    sections = ""
    for c in cats:
        trs = ""
        for _, name, lvl, ms, live, note, p in [s for s in scored if s[0] == c]:
            ev = "<br>".join(f'{html.escape(n)}: <b>{k} of {o}</b> <span class="ci">[{lo:.2f}, {hi:.2f}]</span>'
                             + (f' · {med:.0f} decisions' if med else "") for n, k, o, lo, hi, med in ms) or (
                "<small>being measured: counted as built till then</small>" if lvl == MEASURED else "—")
            trs += (f'<tr><td>{html.escape(name)}{f"<br><small>{html.escape(note)}</small>" if note else ""}</td>'
                    f'<td><span class="tag l{lvl}">{LEVEL[lvl]}</span>{"<span class=tag-live>seen live</span>" if live else ""}</td><td>{ev}</td><td>{bar(p)}</td></tr>')
        sections += (f'<section class="panel paper" id="{c.lower().replace(" ", "-")}"><h2>{html.escape(c)}</h2>'
                     f'<table class="pt"><tr><th>behaviour</th><th>level</th><th>measured</th><th>progress</th></tr>{trs}</table></section>')
    seeds = r["seeds"]
    body = f"""<main class="wrap research">
<nav class="subtab"><a href="index.html">Notes</a><a class="on" href="progress.html">Progress</a></nav>
<section class="panel lead"><div class="eyebrow">Progress · measured {html.escape(r.get("date", ""))}</div>
<h1>What the AI player can do</h1>
<div class="phero">
<div class="phero-side">{ring(overall, 190, 22, prev=was)}
<p class="big">of what a player can do, as the simulator measures it</p>
<p class="small">the mean of {len(cats)} categories, each counting once ({flat:.0f}% if each of the {len(scored)} behaviours
counted once instead); {seen:.0f}% read at the success shares seen, not at the lower end of their
intervals. It measures what it can do, mostly its skills, not how human it is: a scripted bot crafting 300 times an
hour would score as well. A measure of that is being built: a classifier telling its play from people's (nexel-agent #179).</p>
<p class="legend"><span class="key now"></span> now, {html.escape(r.get("date", ""))} · <span class="key was"></span> the generation
before, {BEFORE["date"]}, {BEFORE["label"]}: {was:.0f}%</p>
<ul class="chips">{lead}<li class="chip live"><b>{live_n}</b> seen live</li></ul></div>
<figure class="phero-radar">{radar(by_cat, prev=was_cat)}<figcaption>Each axis one category, 0 at the centre to 100 at the edge.</figcaption></figure>
</div>
<p>Every number on this page comes from a run anyone can repeat: the agent's own scenarios in the game's simulator, on
{len(seeds)} seeds ({seeds[0]} to {seeds[-1]}) that no test and no fix was ever made on, at agent
<code>{html.escape(r.get("agent", "?"))}</code> and game <code>{html.escape(r.get("game", "?"))}</code>.</p></section>
{brain_section()}
<section class="panel paper"><h2>By category</h2><p class="legend"><span class="key now"></span> now ·
<span class="key was"></span> the generation before ({BEFORE["date"]})</p><div class="cards">{summary}</div></section>
{sections}
<section class="panel paper" id="method"><h2>What each percentage means</h2>{SCORE}
<h3>Generations</h3><table class="pt"><tr><th>when</th><th>what it was</th><th>progress</th></tr>
<tr><td>2026-11-28</td><td>gathering, crafting and the house built from nothing measured; no mine, no torch, no bed,
chest or pile of its own</td><td>{bar(GEN_28)}</td></tr>
<tr><td>2026-11-29, morning</td><td>the home's wave, no gear past stone: a home it designed, lit, slept in, stored in; coal
mined; its pile taken back</td><td>{bar(GEN_29M)}</td></tr>
<tr><td>{BEFORE["date"]}</td><td>{BEFORE["label"]}: copper and iron mined, smelted, made into tools, a sword and armour, on
fresh seeds (scored by the same rules, on its own run)</td><td>{bar(was)}</td></tr>
<tr><td>2026-11-30, morning</td><td>no hand-written decision rule left of the ten audited (where to live and
mine, when to sleep, store, fetch, fight on: the planner's or the body's); the body trained on the choices and goals it
plays with. Gear dipped with the game's update, its tools now wearing out (iron sword 17 to 14 of 20 with the agent
unchanged: nexel-agent #185)</td><td>{bar(GEN_30M)}</td></tr>
<tr><td>{html.escape(r.get("date", ""))}, evening</td><td>now, on the same seeds ({seeds[0]} to {seeds[-1]}): the body r73
shipped (in the simulator's gate, first strikes on neighbours 0.196 to 0.019 a near-minute, asks for help done 45% to 81%:
no row here measures either); smelting in the game's furnace. The skills measured here are as they were, but the copper
pickaxe, 12 to 9 of 20 (to be traced). Live, a 30-minute trial failed 33% of its acts, against 65% that morning and 22 to
26% a week before: a repair, not yet a gain</td><td>{bar(overall)}</td></tr>
<tr><td>2026-12-01, night</td><td>live only (the simulator's skills unchanged, so the score above stands): the game now tells
the agent what it could only guess (the height of the people in view, built walls, what is over its head, where a step or
a jump goes up), and its home's level is read off its own land (nexel-agent #206, #207, #212, #214, #216, #217). Two
30-minute trials with the same body: 20.4% and 2.7% of acts failed (33% the night before), the visitor's asks met 6 of 6
both times, 13 and 7 gifts; one first strike and one person killed in the second. It built nothing in either: whether it
can build again is not yet seen live</td><td></td></tr></table></section>
<section class="panel paper" id="protocol"><h2>How it is measured</h2>
<p>A scenario is one task in a fresh world of the game's simulator, the agent alone in it: a seed, a starting pack, a
budget of decisions, and a test read from the game when it ends (the coal in the pack; every cell of the home laid; the
torch on a wall and the campfire outside; the game's spawn on its bed). It succeeds or not; nothing is graded by hand.
The success share is given with its Wilson 95% interval, and the median decisions of the runs that succeeded.</p>
<p>The seeds are held out: tests and fixes use others, so a number here is not one the code was tuned on. The
interval is wide on 20 seeds (20 of 20 is [0.84, 1.00]); that is why the progress uses its lower end.</p>
<p>What is not measured here: how the learned body plays on its own (the research notes' boards), and anything only a
live game shows (talk, other players). A behaviour counts as seen live only from a trial's logs.</p>
<p>To repeat it: <code>PYTHONPATH=src nice -n 10 .venv/bin/python tools/scenarios.py --seeds {len(seeds)}</code> in
<a href="https://github.com/sofianedjerbi/nexel-agent/blob/main/tools/scenarios.py">nexel-agent</a>; the list of
behaviours is <a href="https://github.com/sofianedjerbi/nexel-agent/issues/135">nexel-agent#135</a>, and
<a href="https://github.com/sofianedjerbi/nexel-website/blob/main/tools/make_progress.py">this page's code</a> holds it.</p></section>
</main>"""
    (ROOT / "research" / "progress.html").write_text(page("Progress · Nexel Worlds", body, "../",
                                                          "What Nexel Worlds' AI player can do, measured on held-out seeds, and how far it is from playing like a player.",
                                                          "research"))
    return SITE + "research/progress.html"


if __name__ == "__main__":
    print(progress())
