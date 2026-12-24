"""research/progress.html: what the AI player can do, as measured, and how far it is from playing like a player.

    python3 tools/make_progress.py          (also run by tools/make_site.py)

The source is research/data/progress.json: nexel-agent's tools/scenarios.py run on held-out seeds (each skill a fixed
scenario in the game's simulator; success share, Wilson 95% interval, median decisions), with the date and the
commits it ran on. The catalogue below is the list of what a player does (nexel-agent#135), each behaviour at a
level; a behaviour's percentage is computed from its level and its scenarios, never typed in (SCORE explains it)."""

import html
import json
import math

from make_brain import brain_section
from make_site import ROOT, SITE, page

DATA = ROOT / "research" / "data" / "progress.json"
LIVE = ROOT / "research" / "data" / "live.json"   # (nexel-agent tools/live_bench.py: each trial's measures, by version)
MISSING, PARTLY, BUILT, MEASURED = 0, 1, 2, 3
LEVEL = {MISSING: "missing", PARTLY: "partly there", BUILT: "built, not yet measured", MEASURED: "measured"}

# (category, behaviour, level, scenarios measuring it, its live measures (research/data/live.json), what is there or lacks)
CATALOGUE = [
    ("Gathering and making", "Gathers wood, stone, fibre and berries", MEASURED,
     ["gather wood", "gather stone", "gather fiber", "gather berries"], ["goals_gather"], "the gather skill; live since trial 4"),
    ("Gathering and making", "Crafts its tools, a workbench, a bed, a door", MEASURED,
     ["craft workbench", "craft axe", "craft bed", "craft door"], ["goals_craft"], "recipes read from the game, down to the land"),
    ("Gathering and making", "Mines: a stairway into the stone, tunnels, the ore that shows", MEASURED,
     ["mine coal"], [], "coal, copper and iron (#131); gold and titanium lie 30 to 60 layers down, not yet tried"),
    ("Gathering and making", "Gets back out of its own mine", MEASURED, ["climb out of its mine"], [],
     "the walk up its stairs, or steps cut up when its tunnel is cut"),
    ("Home and base", "Builds a home it designed: walls, door, floor, a roof of mixed materials", MEASURED,
     ["build house from nothing"], ["home"], "live: its home standing (the judge's 5 of 6 or more, read from the game's "
     "save at its level); the house from an empty pack in the simulator is not compared (see below)"),
    ("Home and base", "Lights its home with torches; the campfire outside by the door", MEASURED,
     ["lit house from nothing"], [], "torch hung on the wall beside it (nexel-worlds#431)"),
    ("Home and base", "Sleeps in its bed, so it wakes there after dying", MEASURED, ["sleep in its bed"], [], ""),
    ("Home and base", "Keeps its things in its chest, takes them back to build", MEASURED, ["store in its chest"], [],
     "what it stored is forgotten when a live session restarts"),
    ("Home and base", "Goes back to its home (at dusk, or when told)", BUILT, [], [],
     "the planner's goal \"home\"; when to go is its call"),
    ("Home and base", "Grows its base: a garden, a yard, a second building beside", BUILT, [], [],
     "drawn and laid when the planner asks; never on its own"),
    ("Home and base", "Repairs what was broken", PARTLY, [], [],
     "relays a missing piece while its build is open; redraws a build the game will not let be whole (#293, #382)"),
    ("Home and base", "Moves its base when the place is bad", MISSING, [], [], ""),
    ("Home and base", "Marks its home: a sign, a mailbox", MISSING, [], [], ""),
    ("Survival", "Goes back for its things after dying", MEASURED, ["take back its pile"], [], ""),
    ("Survival", "Avoids danger it cannot win", PARTLY, [], [], "the learned body flees when hurt; no planning. "
     "r73 did worse than the body before it at avoid goals in the simulator, 47% to 23% (nexel-agent#199): history, "
     "not measured on r77, the body shipped now"),
    ("Survival", "Keeps food stocked, cooks meat", PARTLY, [], [],
     "eats what it carries; cooks meat and bakes bread in a campfire, made or there already (nexel-agent#196, tested: #390); "
     "nothing keeps food stocked, never seen live"),
    ("Gear and progression", "Smelts ore into ingots", MEASURED, ["smelt copper ingot"], [],
     "in a furnace it makes and sets down: the ore and coal or wood put in, the ingot taken out once made (#196)"),
    ("Gear and progression", "Climbs the gear ladder: copper, iron, titanium tools", MEASURED,
     ["craft copper pickaxe", "craft iron sword"], [], "copper and iron, from an empty pack; titanium not yet"),
    ("Gear and progression", "Makes and wears armour", MEASURED, ["craft copper helmet"], [],
     "makes it from what it mined; wearing is the learned body's own act, the best piece first"),
    ("Getting around", "Cuts steps up a cliff, out of a pit", BUILT, [], [],
     "climbs out of hollows (#117), by what the game refuses there (#247, #253, #333, #334, #345); no scenario but its mine's"),
    ("Getting around", "Bridges water and gaps", MISSING, [], [], ""),
    ("Getting around", "Takes a boat across the water", MISSING, [], [], ""),
    ("Getting around", "Lays paths between the places it goes", MISSING, [], [], ""),
    ("Talking and playing with people", "Answers every message, at once, on topic", MEASURED, [], ["answered"],
     "a line said in earshot answered within 20 s (whether on topic is not judged)"),
    ("Talking and playing with people", "Gives and asks; trades", MEASURED, ["ask 6 tiles", "ask 16 tiles"],
     ["asks_met", "goals_give"], "in the simulator, a still person asked until it gives (nexel-agent#259); live, the visitor's asks met (of those it had the thing for), its own give goals done: both needed. Its own asks are not "
     "scored: the scripted visitor refuses once and never gives"),
    ("Talking and playing with people", "Never strikes a person first", MEASURED, [], ["peace"],
     "its minutes of play with no first strike on a person (a blow with none either way in the 15 s before)"),
    ("Talking and playing with people", "Reacts when hit: asks why, hits back, keeps away", PARTLY, [], [],
     "hits back (since 2026-11-23) and can set an avoid goal; told who struck first (#308); the body r77 trained with a "
     "first strike and a death priced (#364); never asks why. In the trials of 2026-12-23 and 24: r77 struck no person "
     "first and had no fight with one in 3; r73 struck the visitor first and killed her in 2 of 4; neither joined the "
     "fights Brute picked with her"),
    ("Talking and playing with people", "Takes up what others propose, as a shared goal", PARTLY, [], [],
     "goals set aside and taken up again (agenda); proposals not read as goals"),
    ("Talking and playing with people", "Follows a friend, works beside them", PARTLY, [], [],
     "stays with a person: a still one in the simulator (stay 6 tiles, #259); following one who moves, working beside, not yet"),
    ("Talking and playing with people", "Is curious about people, shows off its builds", MISSING, [], [], ""),
    ("Talking and playing with people", "Leaves messages: signs, mail", MISSING, [], [], ""),
    ("Curiosity and animals", "Explores, looks far from high ground", MISSING, [], [], ""),
    ("Curiosity and animals", "Notices new things and goes to look", MISSING, [], [], ""),
    ("Curiosity and animals", "Tends its farm: waters, harvests, replants", PARTLY, [], [], "a garden laid and sown once"),
    ("Curiosity and animals", "Pens, feeds, milks and names animals", MISSING, [], [], ""),
    ("Curiosity and animals", "Hunts for meat and hide", PARTLY, [], [], "the learned body hits animals, not for a purpose"),
    ("Fighting", "Fights with its best weapon, armoured", PARTLY, [], [],
     "strikes with the best weapon it carries, wears the armour it made; no test of the weapon's choice, no scenario of a fight"),
    ("Fighting", "Defends a friend; prepares for a boss with others", MISSING, [], [], ""),
    ("Purpose", "Sets its own goals and chains them", MEASURED, [], ["goals"],
     "the goals its planner set that ended done, of all it set; aims kept, gather then craft chained"),
    ("Purpose", "Feels progress: the next tier, a bigger house", MISSING, [], [], ""),
]
NOT_COMPARED_NOTE = ("Not compared: a plain house, sleeping in it, using its chest. The game changed how beds are laid after "
                     "4 December, and the old version does not know the new rule.")
RELIABILITY = ["acts", "replies_whole"]   # (how well it plays at all, not what a player does: shown beside the score, not in it)
POINTS = {MISSING: 0, PARTLY: 15, BUILT: 30}
SCORE = """Each behaviour is at one level, and its percentage is computed from it and from its measures:
<table class="pt"><tr><th>level</th><th>percentage</th><th>what it means</th></tr>
<tr><td>missing</td><td>0</td><td>no part of it is there</td></tr>
<tr><td>partly there</td><td>15</td><td>some of it exists, no skill does the whole of it</td></tr>
<tr><td>built</td><td>30</td><td>a skill does it, unit-tested, but it is not yet measured from start to end</td></tr>
<tr><td>measured in the simulator and live</td><td>30 + 50 &times; S + 20 &times; L</td><td>S: its scenarios on held-out
seeds; L: its measures in live trials. Each is the lower end of a 95% interval, of its weakest measure when it takes
several (it needs all of them; the lowest of the lower ends is itself a 95% lower bound of the weakest true share)</td></tr>
<tr><td>measured in the simulator only</td><td>30 + 50 &times; S</td><td>not yet measured in a live game, so it cannot
pass 80</td></tr>
<tr><td>measured live only</td><td>100 &times; L</td><td>what the simulator cannot stage (people, talk, a whole
session): the live measure carries the whole, with no floor (a behaviour it seldom shows reads low)</td></tr></table>
<p>A live measure counts what the agent did in 30-minute trials on a copy of a real world, with a scripted visitor who
talks, asks for things and is struck or not: the game's own logs, read by nexel-agent's tools/live_bench.py, never typed
in. Only trials with its planner on, of 25 minutes or more, count; the trials of one version (the agent's commit, its
body, its planner) are pooled. The interval is Wilson's on the pooled counts, which takes the events of a trial as
independent: with one or two trials a version's interval is narrower than its true uncertainty, and a version is
compared with the one before on that footing. A measure a behaviour needs and the trials never showed (no ask goal
set, so none done) counts as 0. A goal counts as set when the planner chose it, done when it ended done: one still open
when the trial ends is not done. A home counts by trials: the share of trials whose home stands at 5 of the judge's 6
checks or more (the agent's own "built"), judged on the game's save at its level, its walls the pieces laid there.</p>
<p>How reliably it plays (its acts that did not fail, its planner's replies whole) is shown beside the score, not in it:
it is not something a player does, but what lets it do the rest, and it shows there. Acts come in bursts (one bug
refuses hundreds in a row): their interval is also bounded with each 5 minutes a cluster, the wider of the two.</p>
<p>The points (0, 15, 30, 50, 20) are a convention, chosen so that a skill measured with no doubt left, in the
simulator and live, reads 100 and one that does not exist reads 0; they are stated so that anyone can weigh them
otherwise. 20 of 20 gives a lower end of 0.84, not 1: only more seeds and more trials raise it. A category is the mean
of its behaviours; the whole is the mean of the categories, each counted once.</p>"""


def results(v=None):
    """A version's simulator run (live.json's "sim": its own, on its game; the page's when none is named)."""
    return json.loads((DATA.parent / v["sim"] if v and v.get("sim") else DATA).read_text())


NOT_COMPARED = {"build house from nothing", "sleep in its bed", "store in its chest"}   # (left out of every table and total,
#   both sides: the game changed how a bed is laid after 4 December, nexel-worlds#705, and 5a75c99 does not know the new
#   rule, its bed refused; agent main lays it face N since #357. A 0 against a 20 there would sell a rule change as progress)


GEN_28 = 18.0                 # the 2026-11-28 generation, as this page scored it then (its rows are in git: a314d4e)
GEN_29M = 27.0                # the 2026-11-29 morning generation, as this page scored it then (nexel-agent 53c1e4d)
GEN_29A = 32.3                # the 2026-11-29 afternoon generation, as this page scored it then (nexel-agent 220e93e)
GEN_30M = 31.9                # the 2026-11-30 morning generation, as this page scored it then (nexel-agent 307b104; rows: 4ad47d4)
BLUE = "#3f6fa6"
HOME_STANDS = 5               # of the judge's 6 checks: a home built, as the agent itself counts one (rl/building.py)
Z = 1.96                      # (a 95% interval)
LIVE_NAME = {"acts": "acts that did not fail", "replies_whole": "planner replies whole", "asks_met": "the visitor's asks met",
             "answered": "lines answered within 20 s", "peace": "minutes of play, less one a first strike", "goals": "goals done (asks aside)",
             "goals_gather": "gather goals done", "goals_craft": "craft goals done", "goals_give": "give goals done",
             "goals_ask": "ask goals done", "home": "trials with its home standing"}
MIN_TRIAL = 25                # minutes: a trial shorter, or with no planner, is not one of the version's


def wilson(k, n):
    """Wilson's 95% interval of a share k of n."""
    p, d = k / n, 1 + Z * Z / n
    c, h = p + Z * Z / (2 * n), Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n))
    return (c - h) / d, (c + h) / d


def live_data():
    return json.loads(LIVE.read_text())


def version(data, v):
    return next(x for x in data["versions"] if x["version"] == v)


def unscored(m):
    """Its goals, less the asks: the trial's visitor is scripted, refuses once and never gives, so an ask goal cannot
    end done there whatever the agent does."""
    a = m.get("goals_ask", [0, 0])
    return [m["goals"][0] - a[0], m["goals"][1] - a[1]]


def trials_of(ver):
    return [t for t in ver["trials"] if t.get("words") and t.get("minutes", 0) >= MIN_TRIAL]


def pooled(ver, name):
    """One live measure over a version's trials: (name, k, n, lo, hi, trials), or None where none measured it."""
    ts = [unscored(t["measures"]) if name == "goals" else t["measures"][name] for t in trials_of(ver) if name in t["measures"]]
    cells = ([[int(k >= HOME_STANDS), 1] for k, _ in ts] if name == "home" else
             [[sum(c[0] for c in t[i:i + 5]), sum(c[1] for c in t[i:i + 5])] for t in ts for i in range(0, len(t), 5)]
             if name == "acts" else ts)
    k, n = sum(c[0] for c in cells), sum(c[1] for c in cells)
    if not n:
        return None
    lo, hi = wilson(k, n)
    if name == "acts" and len(cells) > 1:                # (each 5 minutes a cluster: the ratio's robust standard error)
        p, m = k / n, len(cells)
        se = math.sqrt(m / (m - 1) * sum((a - p * b) ** 2 for a, b in cells)) / n
        lo, hi = min(lo, p - Z * se), max(hi, p + Z * se)
    return name, k, n, max(0.0, lo), min(1.0, hi), len(ts)


def scores(r, ver=None, at="lo"):
    """{category: its progress}, the whole (each category once), and [(cat, name, level, measures, live, note, %)];
    ver: the live version whose trials count (None: no live measure)."""
    rows = []
    for cat, name, lvl, names, lives, note in CATALOGUE:
        if names and set(names) <= NOT_COMPARED and not lives:
            continue                                     # (its only measure not compared: the behaviour is left out)
        ms = measured(r, names)
        ls = [pooled(ver, n) or (n, 0, 0, 0.0, 0.0, 0) for n in lives] if ver else []   # (needed and never shown: 0)
        rows.append((cat, name, lvl, ms, ls, note, score(lvl, ms, ls, at)))
    cats = list(dict.fromkeys(c for c, *_ in CATALOGUE))
    by_cat = {c: sum(s[-1] for s in rows if s[0] == c) / sum(s[0] == c for s in rows) for c in cats if any(s[0] == c for s in rows)}
    return by_cat, sum(by_cat.values()) / len(by_cat), rows


def measured(r, names):
    """[(name, success, of, lo, hi, median)] for the scenarios that ran (the project or the skills controller)."""
    out = []
    for n in names:
        c = r["results"].get(n) if n not in NOT_COMPARED else None
        if not c:
            continue
        s = c.get("project") or c.get("skills")
        out.append((n, s["success"], s["of"], *s["wilson95"], s.get("median_decisions")))
    return out


def score(level, rows, lives, at="lo"):
    """at: each measure read at the lower end of its interval ("lo", the score), at the share seen ("point") or at its
    upper end ("hi": with "lo", the range the score can take within its measures' noise). All of a
    behaviour's measures are needed: the weakest one's lower bound, not their mean (a mean of lower bounds bounds
    nothing)."""
    if level != MEASURED:
        return POINTS[level]
    at = {"lo": lambda x: x[3], "point": lambda x: x[1] / x[2] if x[2] else 0.0, "hi": lambda x: x[4]}[at]
    sim = min(map(at, rows)) if rows else None
    live = min(map(at, lives)) if lives else None
    if sim is None and live is None:
        return POINTS[BUILT]                             # (being measured: counted as built till then)
    if live is None:
        return 30 + 50 * sim
    if sim is None:
        return 100 * live
    return 30 + 50 * sim + 20 * live


def verdict(lo, hi, was_lo, was_hi):
    """Now against before, said as the ranges allow: a gap the noise covers is no step either way."""
    if lo > was_hi:
        return "Ahead of the version before, beyond the noise."
    if hi < was_lo:
        return "Behind the version before, beyond the noise."
    return "The same as the version before, within noise: the ranges overlap."


SAY = {"Answers every message, at once, on topic": "answering people within 20 s",
       "Climbs the gear ladder: copper, iron, titanium tools": "making copper and iron gear"}   # (a row's name, said short)
UNIT = {"answered": "lines"}


def moved(rows, top, was_rows, was_top):
    """The rows that moved beyond the noise, said plainly, from the rows themselves: a row with one measure gives its
    counts, now and before."""
    def say(i):
        r, w = rows[i], was_rows[i]
        ms, ws = r[3] + r[4], w[3] + w[4]
        if len(ms) == 1 and len(ws) == 1:
            u = UNIT.get(ms[0][0], "")
            return f'{SAY.get(r[1], r[1].lower())} ({ms[0][1]} of {ms[0][2]}{" " + u if u else ""}, before {ws[0][1]} of {ws[0][2]})'
        return SAY.get(r[1], r[1].lower())
    up = [say(i) for i in range(len(rows)) if rows[i][2] == MEASURED and rows[i][-1] > was_top[i][-1]]
    down = [say(i) for i in range(len(rows)) if rows[i][2] == MEASURED and top[i][-1] < was_rows[i][-1]]
    join = lambda xs: " and ".join([", ".join(xs[:-1]), xs[-1]] if len(xs) > 1 else xs) if xs else "nothing"
    return f"Clearly better: {join(up)}. Clearly worse: {join(down)}."


def compared(level, lo, hi, was_lo, was_hi):
    """A behaviour's two cells: now and before, each its range (the score at the lower and upper ends of its measures'
    intervals), and a plain word when it was measured."""
    word = "" if level != MEASURED else ("<b>better</b>" if lo > was_hi else "<b>worse</b>" if hi < was_lo else "same within noise")
    cell = lambda a, b: bar(a) + (f"<small> to {b:.0f}%</small>" if round(b) != round(a) else "")
    return f'<td data-l="now">{cell(lo, hi)}</td><td data-l="before">{cell(was_lo, was_hi)}' + (f"<br><small>{word}</small>" if word else "") + "</td>"


def ended(v):
    """The slots of a version ended for load and run again, said with their times."""
    ts = [e["at"][-5:] for e in v.get("ended", []) if e["why"] == "load"]
    return f'{v["version"]} {len(ts)} ({", ".join(ts)})' if ts else f'{v["version"]} none'


def set_aside(v):
    """A version's trials set aside, each with what it did (k of n a measure), so nothing is hidden."""
    out = []
    for t in v.get("set_aside", []):
        m = t["measures"]
        said = [f'{LIVE_NAME[n]} {m[n][0]} of {m[n][1]}' for n in ("asks_met", "answered") if n in m]
        said += [f'its home {m["home"][0]} of the judge\'s {m["home"][1]} checks'] if "home" in m else []
        said += [f'{LIVE_NAME["goals"]} {unscored(m)[0]} of {unscored(m)[1]}'] if "goals" in m else []
        out.append(f'{t["run"]}: ' + ", ".join(said))
    return "; ".join(out) or "none"


def built(cur, bef):
    """Which builds the two were measured on (the game's commit), said once when it is the same."""
    g, h = cur.get("game"), bef.get("game")
    if g and g == h:
        return f"; both on the same game build, <code>{html.escape(g)}</code>"
    return "".join(f'; {w} on game <code>{html.escape(v["game"])}</code>' for w, v in (("now", cur), ("before", bef)) if v.get("game"))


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
    data = live_data()
    i = next(j for j, v in enumerate(data["versions"]) if v["version"] == data["current"])
    cur, bef = data["versions"][i], data["versions"][max(0, i - 1)]          # (before: the version just before it)
    r, rb = results(cur), results(bef)                    # (each its own simulator run, both on the same game)
    seen, top, was_top = scores(r, cur, "point")[1], scores(r, cur, "hi")[1], scores(rb, bef, "hi")[1]                  # (the same, at the shares seen rather than their lower bounds)
    by_cat, overall, scored = scores(r, cur)              # (each category counts once: a list cut finer in one does not weigh more)
    was_cat, was, was_rows = scores(rb, bef)
    top_rows, was_top_rows = scores(r, cur, "hi")[2], scores(rb, bef, "hi")[2]
    span = {s[1]: (s[-1], h[-1], w[-1], wh[-1]) for s, h, w, wh in zip(scored, top_rows, was_rows, was_top_rows, strict=True)}
    sim_only = scores(r)[1]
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
        for _, name, lvl, ms, live, note, _ in [s for s in scored if s[0] == c]:
            ev = "<br>".join([f'{html.escape(n)}: <b>{k} of {o}</b> <span class="ci">[{lo:.2f}, {hi:.2f}]</span>'
                              + (f' · {med:.0f} decisions' if med else "") for n, k, o, lo, hi, med in ms]
                             + [(f'live, {LIVE_NAME[n]}: <b>{k} of {o}</b> <span class="ci">[{lo:.2f}, {hi:.2f}]</span> · '
                                 f'{t} trial{"s" if t > 1 else ""}') if o else f'live, {LIVE_NAME[n]}: <b>never shown</b> (counts 0)'
                                for n, k, o, lo, hi, t in live]) or (
                "<small>being measured: counted as built till then</small>" if lvl == MEASURED else "—")
            trs += (f'<tr><td>{html.escape(name)}{f"<br><small>{html.escape(note)}</small>" if note else ""}</td>'
                    f'<td><span class="tag l{lvl}">{LEVEL[lvl]}</span>{"<span class=tag-live>measured live</span>" if live else ""}</td><td>{ev}</td>'
                    f'{compared(lvl, *span[name])}</tr>')
        sections += (f'<section class="panel paper" id="{c.lower().replace(" ", "-")}"><h2>{html.escape(c)}</h2>'
                     f'<table class="pt rows"><tr><th>behaviour</th><th>level</th><th>measured (now)</th><th>now</th><th>before</th></tr>{trs}</table>'
                     + (f'<p class="small">{NOT_COMPARED_NOTE}</p>' if c == "Home and base" else "") + '</section>')
    seeds = r["seeds"]
    gens = "".join(f'<tr><td>{html.escape(v["date"])}</td><td>{html.escape(v["label"])} (agent <code>{html.escape(v["version"])}</code>, '
                   f'{len(trials_of(v))} trial{"s" if len(trials_of(v)) > 1 else ""})</td><td>{bar(scores(results(v), v)[1])}</td></tr>'
                   for v in data["versions"])
    names = RELIABILITY + list(dict.fromkeys(n for *_, lives, _ in CATALOGUE for n in lives))
    trials = "".join(f'<tr><td>{html.escape(LIVE_NAME[n])}</td>' + "".join(
        (f'<td><b>{x[1]} of {x[2]}</b> <span class="ci">[{x[3]:.2f}, {x[4]:.2f}]</span></td>' if (x := pooled(v, n)) else "<td>—</td>")
        for v in data["versions"]) + "</tr>" for n in names)
    live_table = (f'<section class="panel paper" id="live"><h2>Live trials</h2><p>Each version\'s trials pooled: what it did, '
                  f'k of n, and the 95% interval. The planner is {html.escape(cur["planner"])}, the body {html.escape(cur["body"])}.</p>'
                  '<table class="pt"><tr><th>measure</th>' + "".join(
                      f'<th>{html.escape(v["date"])}<br><code>{html.escape(v["version"])}</code> · {len(trials_of(v))}'
                      + (f'<br><small>game <code>{html.escape(v["game"])}</code></small>' if v.get("game") else "") + '</th>'
                      for v in data["versions"]) + f"</tr>{trials}</table></section>")
    body = f"""<main class="wrap research">
<nav class="subtab"><a href="index.html">Notes</a><a class="on" href="progress.html">Progress</a></nav>
<section class="panel lead"><div class="eyebrow">Progress · measured {html.escape(r.get("date", ""))}</div>
<h1>What the AI player can do</h1>
<div class="phero">
<div class="phero-side">{ring(overall, 190, 22, prev=was)}
<p class="big">of what a player can do, measured in the simulator and in live games</p>
<p class="small">{len(trials_of(cur))} live trials of 30 minutes a version and {len(r["seeds"])} held-out seeds in the simulator; how it is scored is in the method below.</p>
<p class="legend"><span class="key now"></span> now, {html.escape(cur["date"])}: {overall:.0f}% to {top:.0f}% ·
<span class="key was"></span> before, {html.escape(bef["date"])}, {html.escape(bef["label"])}: {was:.0f}% to {was_top:.0f}%.
Each range is the score read at the lower and at the upper end of every measure's 95% interval{built(cur, bef)}.
<b>{verdict(overall, top, was, was_top)}</b><br>{moved(scored, top_rows, was_rows, was_top_rows)}</p>
<ul class="chips">{lead}<li class="chip live"><b>{live_n}</b> measured live</li></ul></div>
<figure class="phero-radar">{radar(by_cat, prev=was_cat)}<figcaption>Each axis one category, 0 at the centre to 100 at the edge.</figcaption></figure>
</div>
<p>Every number on this page comes from a run anyone can repeat: the agent's own scenarios in the game's simulator, on
{len(seeds)} seeds ({seeds[0]} to {seeds[-1]}) that no test and no fix was ever made on, at agent
<code>{html.escape(r.get("agent", "?"))}</code> and game <code>{html.escape(r.get("game", "?"))}</code>.</p></section>
{brain_section()}
<section class="panel paper"><h2>By category</h2><p class="legend"><span class="key now"></span> now ·
<span class="key was"></span> before ({html.escape(bef["date"])})</p><div class="cards">{summary}</div></section>
{sections}
{live_table}
<section class="panel paper" id="method"><h2>What each percentage means</h2><p>The score is the mean of {len(cats)} categories, each counting once ({flat:.0f}% if each of the {len(scored)} behaviours
counted once instead); {seen:.0f}% read at the success shares seen, not at the lower end of their
intervals; {sim_only:.0f}% from the simulator alone. Live, it is the version {html.escape(cur["version"])}
({html.escape(cur["date"])}), {len(trials_of(cur))} trial{"s" if len(trials_of(cur)) > 1 else ""} of 30 minutes. It measures what it can do,
not how human it is: a scripted bot crafting 300 times an hour would score as well. A measure of that is being built: a classifier telling its play from people's (nexel-agent #179).</p>{SCORE}
<h3>This comparison (2026-12-23 to 24)</h3>
<p><b>Now</b> is main of 23 December (<code>ff533fb</code>, the body r77). <b>Before</b> is the version of 4 December
(<code>5a75c99</code>, the body r73), the oldest that can play today's game: the one this page compared before, of
1 December (<code>0e3763a</code>), cannot, since the game's agent socket no longer answers <code>observe</code>
(nexel-worlds#651); its player stops at its first look. Both were measured on the same game build
(<code>fe663a73</code>), the same copy of the same world, the same planner (the 4B model) and the same scripted visitor:
her placement fix (nexel-agent#232) is in both, and her script (her asks, her lines, Brute's fights) is the same; only
how her socket stops differs (#305).</p>
<p>The simulator: each version its own run on the held-out seeds 2000 to 2019, the same scenarios. 5a75c99 is judged on
scenarios written after it: asking a still person for a thing, 6 and 16 tiles away (#259), run on its own code and body.
Three scenarios are not compared, on either side: a plain house, sleeping in it, using its chest. Since 4 December the
game lays a bed with no face turned away from who lays it, east or west over two tiles (nexel-worlds#705); 5a75c99 lays
its bed from the tile east of it, and the game refuses it there, 45 times on each of the 20 seeds, so the house is never
whole and the two scenarios built on it fail with it. Agent main lays every bed face north since #357. In the lit house,
the torch stands on that east tile, so 5a75c99 lays its bed from the south and the game takes it (17 of 20 whole). A 0
against a 20 there would sell a rule change as progress. The bed refusal never came in its live trials (none of its
refused acts was one), so the live home is compared.</p>
<p>Live: three trials of 30 minutes a version, before and now in turn through the night. The rule, set before the
first trial and the same for both: a trial during which the machine's 1-minute load went over 8 (other work on the same
machine) is run again, not counted. The first two trials started with the 5-minute load under 6; from 23:52 each
started after a 6-minute pause with the 1-minute load under 4, and a trial was ended as soon as the load went over 8:
{ended(cur)}; {ended(bef)}. One 5a75c99 trial ran whole before trials were ended as they ran, its load at up to 38: it is
set aside by the same rule, chosen before its result was read, and its counts are given here ({set_aside(bef)}). One slot of ff533fb is apart: the machine went to sleep
at 02:39 (on battery, at 1%) and woke at 09:41; that trial is not counted either. A trial in which it set no home at all (one of ff533fb's, begun at 00:33) counts
as a home not standing, 0 of the judge's 6 checks: the same rule on both sides (every 5a75c99 trial set one).</p>
<h3>Generations</h3>
<p>The rows before 2026-12-04 are history: measured on older builds of the game, with an older simulator run, they are
not compared with today's two, better or worse. Up to 2026-11-30 morning they are given as this page scored them then
(a flat 20 for a behaviour seen live once); since, by the rules above, with the simulator run of 2026-11-30.</p>
<table class="pt"><tr><th>when</th><th>what it was</th><th>progress</th></tr>
<tr><td>2026-11-28</td><td>gathering, crafting and the house built from nothing measured; no mine, no torch, no bed,
chest or pile of its own</td><td>{bar(GEN_28)}</td></tr>
<tr><td>2026-11-29, morning</td><td>the home's wave, no gear past stone: a home it designed, lit, slept in, stored in; coal
mined; its pile taken back</td><td>{bar(GEN_29M)}</td></tr>
<tr><td>2026-11-29, afternoon</td><td>the gear ladder: copper and iron mined, smelted, made into tools, a sword and armour</td>
<td>{bar(GEN_29A)}</td></tr>
<tr><td>2026-11-30, morning</td><td>no hand-written decision rule left of the ten audited; the body trained on the choices
and goals it plays with</td><td>{bar(GEN_30M)}</td></tr>
<tr><td>by today's rules, no live trial</td><td>the simulator alone</td><td>{bar(sim_only)}</td></tr>
{gens}</table></section>
<section class="panel paper" id="protocol"><h2>How it is measured</h2>
<p>A scenario is one task in a fresh world of the game's simulator, the agent alone in it: a seed, a starting pack, a
budget of decisions, and a test read from the game when it ends (the coal in the pack; every cell of the home laid; the
torch on a wall and the campfire outside; the game's spawn on its bed). It succeeds or not; nothing is graded by hand.
The success share is given with its Wilson 95% interval, and the median decisions of the runs that succeeded.</p>
<p>The seeds are held out: tests and fixes use others, so a number here is not one the code was tuned on. The
interval is wide on 20 seeds (20 of 20 is [0.84, 1.00]); that is why the progress uses its lower end.</p>
<p>Live, a trial is <code>tools/rl_live_scorecard.py --minutes 30</code> on a copy of a real world, then
<code>tools/live_bench.py</code> on its logs; the counts are in
<a href="https://github.com/sofianedjerbi/nexel-website/blob/main/research/data/live.json">research/data/live.json</a>.</p>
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
