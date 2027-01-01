"""The menu of this hackathon: pick a step, and it checks numbers, sends the requests to a free AI, looks up the AI's quotes, and counts your verdicts.

    python kit/menu.py             the menu (the start file opens it)
    python kit/menu.py --do 1.2    one step, then stop

Every step also works without this menu: LEARN.docx says what to open and what to count.
"""
import html
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

sys.dont_write_bytecode = True
KIT = Path(__file__).resolve().parent
ROOT = KIT.parent
MINE = KIT / "my-work"                     # everything that this menu or an AI makes for the learner
STATE = MINE / "results.json"
NOWIN = 0x08000000 if os.name == "nt" else 0
NAME = "error-checking"
ARTICLE = MINE / "dunbar.txt"            # the open text of the real paper, fetched to this computer; it is not part of the kit
STEPS = [
    ("Part 1: Numbers that do not fit", [("1.1", "Look for errors yourself"), ("1.2", "Let a program check the numbers"), ("1.3", "Count who found what")]),
    ("Part 2: A real paper", [("2.1", "Flags: what do they do to the claim?"), ("2.2", "Let an AI read the whole paper"), ("2.3", "Check the AI, quote by quote")]),
    ("Part 3: The plan and the paper", [("3.1", "Compare them yourself"), ("3.2", "Let an AI compare, and count")]),
    ("Part 4: Say it well", [("4.1", "Your verdict, and a friendly question")]),
]
TITLES = {k: t for _, ss in STEPS for k, t in ss}
ANSWERS = iter(Path(os.environ["HACKATHON_ANSWERS"]).read_text(encoding="utf-8").splitlines()) if os.environ.get("HACKATHON_ANSWERS") else None
SPENT = set()                              # models that failed since the menu was opened: not offered again
RULES = {"$schema": "https://opencode.ai/config.json", "share": "disabled", "autoupdate": False,
         "permission": {"edit": "allow", "bash": "deny", "external_directory": "deny", "webfetch": "deny", "websearch": "deny"}}


def helper(f):
    try:
        spec = importlib.util.spec_from_file_location(Path(f).stem, ROOT / f)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m
    except Exception:
        return None


share, free, checker = helper("share/share.py"), helper("free-ai/free_ai.py"), helper("kit/checker.py")


def load(f, default):
    try:
        return json.loads(Path(f).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


RELEASE = load(ROOT / "start/release.json", {})
state = {"done": [], "tries": {}, "model": "", "from": {}, "counts": {}, **load(STATE, {})}


def save():
    MINE.mkdir(exist_ok=True)
    STATE.write_text(json.dumps(state, indent=1), encoding="utf-8")


def tell(event, step, error="none", **more):
    """One short message, only after a yes on the start page, only from the released zip."""
    if share and RELEASE:
        share.event(ROOT, event=event, hackathon=NAME, version=RELEASE["version"], step=step, error=error, run="again" if "1.1" in state["done"] else "first",
                    attempt=share.bucket_attempt(state["tries"].get(step, 1)), **more)


class Back(Exception):
    """The learner typed q inside a step: back to the menu, the step stays open."""


def ask(q, default="", in_menu=False):
    if ANSWERS is not None:
        a = next(ANSWERS, "q").strip()
        print(f"{q} {a}")
    else:
        try:
            a = input(q + " ").strip()
        except (EOFError, KeyboardInterrupt):
            a = "q"
    if a.lower() == "q" and not in_menu:
        raise Back
    return a or default


def yes(q):
    while True:
        a = ask(f"  {q} [y/n]").lower()
        if a[:1] in ("y", "n"):
            return a[0] == "y"
        print("  Please type y or n.")


def number(q, top=50):
    while True:
        a = ask(f"  {q}")
        if a.isdecimal() and int(a) <= top:
            return int(a)
        print(f"  Please type a whole number, 0 to {top}.")


def text(f):
    return f.read_text(encoding="utf-8", errors="replace").strip() if f.is_file() else ""


def write(name, content):
    MINE.mkdir(exist_ok=True)
    (MINE / name).write_text(content.rstrip() + "\n", encoding="utf-8")


def show(*files):
    """Texts open in a simple editor, everything else in its usual program."""
    for p in files:
        if not p.exists():
            continue
        name = p.relative_to(ROOT).as_posix()
        if os.environ.get("HACKATHON_NO_BROWSER"):
            print(f"  (would open {name})")
            continue
        try:
            plain = p.suffix in (".txt", ".R")
            if os.name == "nt":
                subprocess.Popen(["notepad.exe", str(p)]) if plain else os.startfile(p)
            elif sys.platform == "darwin":
                subprocess.Popen(["open", *(["-t"] if plain else []), str(p)])
            else:
                subprocess.Popen(["xdg-open", str(p)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print(f"  Opened {name}.")
        except OSError:
            print(f"  Open {name} yourself. It is in {ROOT}")


# ---- a free AI ----------------------------------------------------------------------------------------------------
def opencode():
    """The program itself. On Windows the installer puts a .cmd file in front of it, which spoils longer requests."""
    if os.environ.get("HACKATHON_OPENCODE"):
        return os.environ["HACKATHON_OPENCODE"].split("|")
    f = shutil.which("opencode")
    if f and os.name == "nt" and not f.lower().endswith(".exe"):
        near = [p for g in ("node_modules/@opencode/cli/bin/opencode.exe", "node_modules/opencode-ai/bin/opencode.exe", "node_modules/opencode-*/bin/opencode.exe") for p in Path(f).parent.glob(g)]
        f = str(near[0]) if near else f
    own = Path.home() / ".opencode/bin" / ("opencode.exe" if os.name == "nt" else "opencode")
    return [f] if f else [str(own)] if own.is_file() else None


def send(model, give, prompt, wanted, seconds=300):
    """One request in an empty folder that holds only the files in give: the AI sees no answers and not what another AI wrote.
    Returns (folder, problem); problem is '' when every wanted file is there."""
    d = Path(tempfile.mkdtemp(prefix="error-checking-")).resolve()      # on a Mac the temporary folder is reached through a link
    for src, name in give:
        shutil.copytree(src, d / name) if src.is_dir() else shutil.copy(src, d / name)
    (d / "opencode.json").write_text(json.dumps(RULES), encoding="utf-8")
    try:
        p = subprocess.run([*opencode(), "run", "-m", model, prompt], cwd=d, env={**os.environ, "PWD": str(d)}, stdin=subprocess.DEVNULL, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=seconds, creationflags=NOWIN)
    except subprocess.TimeoutExpired:
        return d, "ai_silent"
    except OSError:
        return d, "missing_tool"
    out = p.stdout + p.stderr
    if all(text(d / f) for f in wanted):
        return d, ""
    return d, "ai_limit" if re.search(r"limit|quota|too many requests|\b429\b", out, re.I) else "other" if p.returncode else "check_failed"


WHY = {"ai_limit": "its free limit is reached for now", "ai_silent": "no answer after 5 minutes", "check_failed": "it answered, but did not write the file it was asked for",
       "missing_tool": "OpenCode did not start", "other": "it stopped with an error"}


def models(n, avoid=()):
    """The next n free models for this computer, from different services when possible."""
    have, out, tried = free.connected(), [], set(SPENT) | set(avoid)
    if state["model"] and state["model"] not in tried:
        out.append(state["model"])
        tried.add(state["model"])
    while len(out) < n and (m := free.next_model(out[-1] if out else "", have=have, tried=tried)):
        out.append("/".join(m))
        tried.add(out[-1])
    return out


def no_ai(step, why="This menu found no OpenCode program, so it cannot send the request."):
    print(f"  {why}\n  You go on with answers that free AIs gave earlier to the same requests. They are real, with their mistakes.")
    tell("step_no_ai", step)


def ready():
    return bool(free and opencode())


def failed(step, model, why):
    SPENT.add(model)
    print(f"  {model}: {WHY[why]}.")
    tell("step_failed", step, why, model=model.split("/", 1)[-1])


def one(step, give, prompt, wanted, avoid=(), good=lambda d: True):
    """One request; when a model fails, the next one is offered. Returns (folder, model) or (None, '')."""
    while True:
        m = models(1, avoid)
        if not m:
            print("  Every free model on this computer has been tried. Try again in an hour. Never enter a bank card.")
            return None, ""
        a = ask(f"  Send this to {m[0]}? It takes 1 to 5 minutes. [Enter] yes, [m] another model, [n] without the AI:").lower()
        if a[:1] == "n":
            return None, ""
        if a == "m":
            SPENT.add(m[0])
            state["model"] = ""
            continue
        print("  Working. You can read on in the meantime...")
        d, why = send(m[0], give, prompt, wanted)
        if not why and not good(d):
            why = "check_failed"
        if not why:
            state["model"] = m[0]
            return d, m[0]
        shutil.rmtree(d, ignore_errors=True)
        failed(step, m[0], why)
        if state["model"] == m[0]:
            state["model"] = ""
        if why == "missing_tool":
            return None, ""


def flagged(f):
    return [r for r in checker.read(text(f)) if r["says"] not in ("", "fits")]


def choose(q, options):
    """A letter for one of the options."""
    while True:
        print("\n".join(f"      {k}  {v}" for k, v in options.items()))
        a = ask(f"  {q}").lower()[:1]
        if a in options:
            return a
        print(f"  Please type one of these letters: {', '.join(options)}.")


# ---- Part 1 -------------------------------------------------------------------------------------------------------
PLANTED = [("result 4: p = .032 does not fit F(1, 116) = 2.41", "it should be .123, so this is no evidence for a difference", True),
           ("result 6: p = .26 does not fit chi2(2) = 7.31", "it should be .026, probably a typing error, but it turns 'did not differ' around", True),
           ("result 7: t(148) needs 150 people", "the study has 120. The p value itself fits", False),
           ("result 8: an average of 3.47", "20 whole numbers cannot give it: 20 x 3.47 = 69.4. Possible are 3.45 and 3.50", False),
           ("the abstract: walkers remembered more words", "result 3 says p = .139: the study did not show that", False)]


def s11():
    show(KIT / "MY-NOTES.txt")
    print("  First your guesses, in MY-NOTES.txt under 1.1.")
    ask("Press Enter when your guesses are saved:")
    show(KIT / "paper-A.txt")
    print("  A short, invented paper with five planted errors. Ten minutes, no AI. Compare the numbers with each other, and the words with the numbers.\n"
          "  Write every error that you find into MY-NOTES.txt under 1.1.")
    while a := ask("  Type a test result to get its p value, such as t(28) = 2.10, or press Enter when your list is saved:"):
        r = checker.read(a)
        print("  " + (f"p {checker.three(r[0]['p'])} (two-sided)" if r else "Write it like this: t(28) = 2.10   F(2, 57) = 3.02   r(38) = .27   chi2(1, N = 90) = 3.20"))
    return True


def s12():
    out = "\n".join(checker.report(text(KIT / "paper-A.txt")))
    write("checker-paper-A.txt", out)
    print("\n".join("  " + x for x in out.splitlines()))
    print("  The program works out each p value from the test result next to it, and flags what does not fit. It knows nothing else about the paper.\n"
          "  Look at each flag in paper-A.txt: is it an error? And which errors on your list did it not flag? Result 8 is missing above: why?")
    ask("Press Enter when you have looked at the three flags:")
    print("  Result 2 is no error. The paper says that this test was one-sided, and that it was planned so. Half of .083 is .041. A flag is a question, and the paper answers this one.\n  Result 8 is missing because it has no p value: the program does not read it.")
    return True


def s13():
    print("  The five planted errors. Say for each whether you found it in step 1.1.")
    you = 0
    for i, (what, why, _) in enumerate(PLANTED, 1):
        print(f"\n  {i}. {what}: {why}.")
        you += yes("Did you find it?")
    mine = number("How many other things did you call an error? (Result 2, for example, is none.)")
    n = sum(x[2] for x in PLANTED)
    state["counts"]["numbers"] = {"you": you, "program": n, "false": mine}
    print(f"\n  Found, of 5: you {you} (and {mine} false alarm(s)), the program {n} (and 1 false alarm). Compare with your guesses in MY-NOTES.txt.")
    print("  The program sees one thing, in every result, and never gets tired. Whether 120 people can give t(148), and whether the abstract says what the results say, it does not ask.")
    return True


# ---- Part 2 -------------------------------------------------------------------------------------------------------
EFFECTS = {"n": "nothing: a slip, and the claim stands as before", "c": "the claim gets weaker, or depends on a choice that the authors made", "d": "I cannot tell without the data"}
FLAGS = {16: ("nc", "F2,160: the first number of an F test is the number of groups minus 1, so two sexes give 1 and not 2. With F1,160 the p is .956, which fits up to rounding. Almost surely a typing error, and nobody claims anything from it.", "n"),
         19: ("", "This is one of the two main results. The authors tested it one-sided, and say why on page 3. Two-sided it is .068, above .05; they print that number themselves on page 9. "
              "No plan from before the study is mentioned. Whether you accept it depends on whether one-sided was decided before they saw the data.", "c"),
         21: ("", "Either the F or the p is a typing error. Neither would be below .05, and the authors claim no difference here.", "n"),
         22: ("", "The other main result. One-sided gives .0194, which is .019 and not .020: a rounding slip. Two-sided it is .039, still below .05.", "n")}


def s21():
    show(KIT / "dunbar/results.txt")
    print("  22 test results from a real paper, the first part of its results: does an emotional film raise the pain threshold, and make people feel closer to their group?\n"
          "  Open the paper too, it is free: https://doi.org/10.1098/rsos.160288 . The results are on pages 4 and 5, the statistics at the end of the methods, on page 3.\n")
    out = "\n".join(checker.report(text(KIT / "dunbar/results.txt")))
    write("checker-dunbar.txt", out)
    print("\n".join("  " + x for x in out.splitlines()))
    flags = [(n, r) for n, r in enumerate(checker.read(text(KIT / "dunbar/results.txt")), 1) if r["says"] != "fits"]
    print("\n  For each flag: find the sentence in the paper, and decide what it does to the claim of the paper. Most results are fine: that is worth knowing, too.")
    same = 0
    for n, r in flags:
        print(f"\n  Result {n}: {r['text']}, worked out p {checker.three(r['p'])}")
        a = choose("What does it do to the claim?", EFFECTS)
        _, why, ours = FLAGS[n]
        same += a == ours
        print(f"  We say: {EFFECTS[ours]}.\n  {why}")
    state["counts"]["flags"] = same
    print(f"\n  {len(flags)} of {len(checker.read(text(KIT / 'dunbar/results.txt')))} flagged: compare with your guess in MY-NOTES.txt under 1.1. You and we agree on {same} of {len(flags)}. Where we do not, write into MY-NOTES.txt under 2.1 who is right, and why.")
    show(KIT / "MY-NOTES.txt")
    ask("Press Enter when you are done:")
    return True


SOURCE = "https://www.ebi.ac.uk/europepmc/webservices/rest/PMC5043313/fullTextXML"


def article():
    """The open text of the paper (CC BY 4.0), from Europe PMC, saved on this computer. '' when it cannot be fetched."""
    if text(ARTICLE):
        return text(ARTICLE)
    try:
        q = urllib.request.Request(os.environ.get("HACKATHON_ARTICLE") or SOURCE, headers={"User-Agent": "hackathon-error-checking"})
        with urllib.request.urlopen(q, timeout=90) as a:
            x = a.read().decode("utf-8")
        parts = [x[x.index(f"<{k}"):x.index(f"</{k}>")] for k in ("abstract", "body")]
    except (OSError, ValueError):
        return ""
    t = re.sub(r"</?(?:italic|bold|sub|sup)\b[^>]*>", "", "\n".join(parts))
    t = re.sub(r"</(?:p|title|caption)>", "\n\n", re.sub(r"<title>", "\n\n## ", t))
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    t = re.sub(r"\n\s*\n+", "\n\n", re.sub(r"[^\S\n]+", " ", t))
    write(ARTICLE.name, "Dunbar et al. (2016), Royal Society Open Science, 3, 160288. https://doi.org/10.1098/rsos.160288 (CC BY 4.0). Text only, from Europe PMC; figures and references left out.\n" + t)
    return text(ARTICLE)


READ = ("Read paper.txt, a published experiment, completely. Look only at what a calculation of p values cannot see. For each of these five points write what you find into answer.txt: "
        "1 how people got into the groups; 2 whether people were tested together, and whether the analysis takes that into account; 3 who was left out, by which rule, and whether the rule was set before; "
        "4 one-sided tests, and how the authors justify them; 5 whether the numbers in the brackets of the tests (degrees of freedom) fit the number of people. "
        "Give for each point one line that starts with QUOTE: and holds one sentence or test result, copied word for word from paper.txt, and then one or two lines: is it a problem, and what does it do to the main claim? "
        "If something is fine, say so. Do not guess at motives. Use only paper.txt, not the web.")


def keep(f):
    """An answer that is already there, from an earlier try or pasted by the learner, is not thrown away without asking."""
    if not text(MINE / f) or not yes(f"There is already an answer in kit/my-work/{f}. Use it?"):
        return False
    state["from"].setdefault(f, "an AI of your own")
    return True


def s22():
    print("  The program saw numbers only. Now an AI reads the whole paper: how people were chosen, who was left out, what was planned.")
    have = article()
    if not have:
        print("  The text of the paper could not be fetched from Europe PMC. Is this computer online? You can go on with the recorded answer.")
        tell("step_failed", "2.2", "network")
    if not keep("ai-paper.txt"):
        d, m = one("2.2", [(ARTICLE, "paper.txt")], READ, ["answer.txt"], good=lambda x: len(quotes(text(x / "answer.txt"))) >= 3) if have and ready() else (None, "")
        if d:
            write("ai-paper.txt", text(d / "answer.txt"))
            shutil.rmtree(d, ignore_errors=True)
            state["from"]["ai-paper.txt"] = m
        else:
            no_ai("2.2", "You go on without your own AI." if ready() else "This menu found no OpenCode program, so it cannot send the request.")
            write("ai-paper.txt", text(KIT / "recorded/paper-A.txt"))
            state["from"]["ai-paper.txt"] = "recorded"
    show(MINE / "ai-paper.txt")
    print("  Read it. Which point would matter most for the claim, if it is right? Step 2.3 checks whether it is.")
    return True


def quotes(answer):
    """The quotes of an AI's answer, without the marks around them."""
    return [q for x in re.findall(r"QUOTE:[*_ ]*(.+)", answer) if (q := x.strip(" *_\"'“”‘’`"))]


def plain(s):
    """Only letters, digits and signs that change a number: spaces, line ends and kinds of quotation marks do not count."""
    return re.sub(r"[^a-z0-9.=<>-]", "", s.lower().replace("−", "-").replace("–", "-").replace("—", "-"))


def found(quote, paper):
    """Is every piece of the quote in the paper? An AI may leave something out with ... ."""
    pieces = [plain(x).strip(".") for x in re.split(r"\.\.\.|…|\[[^\]]*\]", quote)]
    pieces = [x for x in pieces if x]
    if len(pieces) > 1 and min(map(len, pieces)) < 8:
        return False                       # a few letters stand everywhere: that shows nothing
    return bool(pieces) and bool(re.search(".{0,600}?".join(map(re.escape, pieces)), plain(paper)))     # in this order, and close together


def s23():
    answer = text(MINE / "ai-paper.txt")
    if not answer:
        return later("There is no answer of an AI yet: step 2.2 gets one.")
    paper, qs = article(), quotes(answer)
    n = None
    if paper and qs:
        n = 0
        for q in qs:
            ok = found(q, paper)
            n += ok
            print(f"  {'FOUND    ' if ok else 'NOT FOUND'}  {q[:110]}{'...' if len(q) > 110 else ''}")
        print(f"  {n} of {len(qs)} quotes stand in the paper. A quote that is not found may be shortened or changed: look yourself before you call it invented.")
    else:
        print("  Without the text of the paper the program cannot look up the quotes. Open the paper at https://doi.org/10.1098/rsos.160288 and search for them (Ctrl+F, on a Mac Cmd+F).")
        if not yes("Do you have the paper open?"):
            return later("This step needs the paper, on the screen or on paper.")
    show(MINE / "ai-paper.txt")
    print("\n  A found quote says only that the words are there. Choose three points of the AI, and read the place in the paper: two that matter most for the claim, and one that the AI calls fine.")
    picked = []
    while len(picked) < 3:
        i = number(f"The number of your {('first', 'second', 'third')[len(picked)]} point, as in the answer:", 20)
        if i in picked or not i:
            print("  Another number, please.")
        else:
            picked.append(i)
    good = sum(yes(f"Point {i}: is what the AI says about it right, as the paper tells it?") for i in picked)
    state["counts"]["ai"] = {"quotes": n, "of": len(qs), "right": good}
    print(f"  {good} of 3 points hold. If all three do, look at the others too: a quote that is found proves no conclusion. Write into MY-NOTES.txt under 2.3 which of them weighs most, and what it does to the claim.\n  Our list is in answers/steps-key.docx. Another AI, asked the same: kit/recorded/paper-B.txt.")
    return True


# ---- Part 3 -------------------------------------------------------------------------------------------------------
CHANGES = [("who was left out", "the plan has two reasons; the paper adds a third: 9 people who guessed the hypothesis. Had these 9 stayed in, there would be 249 people, not the planned 240"),
           ("the main measure", "the plan takes the mean of five items, the paper the mean of three of the five, and does not say why"),
           ("the test", "the plan says Welch's t-test; the paper uses a regression with age, gender and decision difficulty"),
           ("the back-up plan", "'an appropriate alternative analysis' names none. So whatever was done fits the plan, and the right word is TOO VAGUE, not CHANGED"),
           ("the second outcome", "the plan promises decision difficulty as a second outcome; the paper measures it and gives no result for it")]


def s31():
    show(KIT / "plan/plan.txt", KIT / "plan/paper.txt", KIT / "MY-NOTES.txt")
    print("  An invented study. Its authors wrote a plan before they collected data. Ten minutes, no AI: what does the paper do in another way than the plan says, and does it tell you?\n"
          "  Look also for a place where the plan itself is so vague that anything would fit. Write your list into MY-NOTES.txt under 3.1.")
    ask("Press Enter when your list is saved:")
    return True


COMPARE = ("plan.txt is the plan that the authors wrote before the study, paper.txt is their paper. Compare them point by point: hypotheses, number of people, who is left out (check that the numbers add up), missing answers, "
           "the main measure and how it is scored, the test, the back-up plan, what was only to be explored. Write into answer.txt, one line per point: what the plan says, what the paper says, and one of these: "
           "SAME, CHANGED AND SAID SO, CHANGED AND NOT SAID, PLAN TOO VAGUE. Judge the meaning, not the wording. Use only these two files.")


def s32():
    if not keep("ai-plan.txt"):
        d, m = one("3.2", [(KIT / "plan/plan.txt", "plan.txt"), (KIT / "plan/paper.txt", "paper.txt")], COMPARE, ["answer.txt"]) if ready() else (None, "")
        if d:
            write("ai-plan.txt", text(d / "answer.txt"))
            shutil.rmtree(d, ignore_errors=True)
            state["from"]["ai-plan.txt"] = m
        else:
            no_ai("3.2", "You go on without your own AI." if ready() else "This menu found no OpenCode program, so it cannot send the request.")
            write("ai-plan.txt", text(KIT / "recorded/plan-A.txt"))
            state["from"]["ai-plan.txt"] = "recorded"
    show(MINE / "ai-plan.txt")
    print("  The five places where plan and paper differ, or the plan is too vague. For each: did you find it, did the AI?")
    got = {"you": 0, "ai": 0}
    for i, (what, why) in enumerate(CHANGES, 1):
        print(f"\n  {i}. {what}: {why}.")
        got["you"] += yes("Did you find it?")
        got["ai"] += yes("Did the AI name it, and judge it as we do?")
    got["false"] = number("How many other points did the AI call changed? Look each one up in the two files:")
    state["counts"]["plan"] = got
    print(f"\n  Found, of 5: you {got['you']}, the AI {got['ai']} (and {got['false']} more to look at). The AI was told where to look, and you were not. None of this shows that anybody cheated: a change can be sensible. The reader has to be told.")
    return True


# ---- Part 4 -------------------------------------------------------------------------------------------------------
def s41():
    c = state["counts"]
    a, f, p = c.get("numbers", {}), c.get("ai", {}), c.get("plan", {})
    lines = ["Your results", f"Planted errors found, of 5: you {a.get('you', '-')}, the program {a.get('program', '-')}. False alarms: you {a.get('false', '-')}, the program 1.",
             f"Flags in the real paper: 4 of 22 results. You and we agree on {c.get('flags', '-')} of 4.",
             f"The AI's quotes found in the paper: {'-' if f.get('quotes') is None else f['quotes']} of {f.get('of', '-')}; points that hold when you looked: {f.get('right', '-')} of 3 ({state['from'].get('ai-paper.txt', '-')}).",
             f"Plan and paper, of 5: you {p.get('you', '-')}, the AI {p.get('ai', '-')} ({state['from'].get('ai-plan.txt', '-')})."]
    write("MY-RESULTS.txt", "\n".join(lines))
    print("\n".join("  " + x for x in lines))
    show(KIT / "MY-NOTES.txt")
    print("  Write into MY-NOTES.txt under 4.1: how well does the real paper support its claim, which two findings decide that, one friendly question to its authors, and your own rule for the next flag.\n"
          "  It is an exercise: do not send it. Ask about decisions, not about motives.")
    ask("Press Enter when it is saved:")
    print("  Our answer is in answers/steps-key.docx under 4.1. Now the last section of the guide, *Where was the AI wrong*; then do tasks/after.docx, and compare with answers/tasks-key.docx.")
    return True


def later(why):
    """Not done, but nothing went wrong: the learner decides."""
    print(f"  {why}\n  The step stays open. You can go on, and come back to it.")


DO = {"1.1": s11, "1.2": s12, "1.3": s13, "2.1": s21, "2.2": s22, "2.3": s23, "3.1": s31, "3.2": s32, "4.1": s41}


def do(step):
    state["tries"][step] = state["tries"].get(step, 0) + 1
    print(f"\n=== {step} {TITLES[step]} ===  (q goes back to the menu)")
    try:
        ok = DO[step]()
    except Back:
        print("  Back to the menu. The step stays open.")
        ok = None
    except OSError as e:
        print(f"  A file could not be read or written: {e}\n  If it is open in another program, close it. If it is missing, unpack the zip again. Then choose this step again.")
        tell("step_failed", step, "permission")
        ok = False
    if ok:
        if step not in state["done"]:
            if step in ("1.3", "2.3", "3.2"):
                tell("finish_line", step)
            if step == "4.1":
                tell("finished", step)
            state["done"].append(step)
    try:
        save()
    except OSError:
        print("  Your progress could not be saved. Move the folder to Documents and start again.")
    return ok


def menu():
    while True:
        print("\nError-checking: a flag is a question. Type the number of a step, or 0 to close.")
        nxt = next((k for k in TITLES if k not in state["done"]), "")
        for part, steps in STEPS:
            print(f"\n {part}")
            for k, t in steps:
                print(f"   {k}  {t}{'  (done)' if k in state['done'] else ''}")
        a = ask(f"\nStep{f' [Enter: {nxt}]' if nxt else ''}:", nxt, in_menu=True)
        if a.lower() in ("0", "q", ""):
            print("Closed. Your work is in kit/my-work, and the menu goes on from here next time.")
            return 0
        if a in DO:
            do(a)
        else:
            print("That is not one of the numbers.")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if len(sys.argv) == 3 and sys.argv[1] == "--do" and sys.argv[2] in DO:
        sys.exit(0 if do(sys.argv[2]) else 1)
    sys.exit(menu())
