"""The kit's own tests: the answers in the key are right, the whole menu works with and without an AI, and every number in the texts comes from the files.
To test the zip that people download: unpack it and set HACKATHON_ROOT to the unpacked folder."""
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
TRY = Path(os.environ.get("HACKATHON_ROOT") or ROOT)
NOWIN = 0x08000000 if os.name == "nt" else 0


def read(f):
    return (ROOT / f).read_text(encoding="utf-8")


def module(f):
    spec = importlib.util.spec_from_file_location(Path(f).stem + "_t", ROOT / f)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


menu, ck = module("kit/menu.py"), module("kit/checker.py")
KEY = read("answers/steps-key.md")

# A page as Europe PMC sends it, with our own words, and a stand-in for an AI that quotes it: two right quotes, one shortened, one invented.
ARTICLE = ("<article><front><abstract><p>People felt better.</p></abstract></front><body><sec><title>Results</title><p>The film changed the mood, "
           "<italic>F</italic><sub>1,188</sub> = 3.37, <italic>p</italic> = 0.034 &amp; nothing else &#8211; that is all we saw on that day.</p></sec></body></article>")
STAND_IN = '''
import os, sys
from pathlib import Path
m, prompt = sys.argv[sys.argv.index("-m") + 1], sys.argv[-1]
with open(os.environ["SEEN"], "a", encoding="utf-8") as f: f.write(m + " | " + ",".join(sorted(p.name for p in Path(".").iterdir())) + "\\n")
if os.environ.get("AI_LIMIT"): sys.exit("429 too many requests, the free limit is reached")
if os.environ.get("NO_QUOTES"): Path("answer.txt").write_text("All is fine.")
elif "QUOTE:" in prompt: Path("answer.txt").write_text('1\\nQUOTE: "The film changed the mood, F1,188 = 3.37, p = 0.034"\\n- **QUOTE:** People felt better.\\nQUOTE: The film changed ... on that day.\\nQUOTE: They were chosen by chance.\\n')
else: Path("answer.txt").write_text("the test: CHANGED AND NOT SAID")
'''


class Kit:
    def __init__(self):
        self.top = Path(tempfile.mkdtemp(prefix="error-checking-test-")).resolve()
        self.d = self.top / "kit with space ü"
        shutil.copytree(TRY, self.d, ignore=shutil.ignore_patterns(".git", "dist", "tmp", "__pycache__", "*.docx", "*.pptx", "my-work"))
        (self.top / "ai.py").write_text(STAND_IN, encoding="utf-8")
        (self.top / "article.xml").write_text(ARTICLE, encoding="utf-8")
        self.seen = self.top / "seen.txt"

    def go(self, answers, *args, ai=False, online=True, **env):
        f = self.top / "answers.txt"
        f.write_text("\n".join(answers), encoding="utf-8")
        e = {**os.environ, "HACKATHON_ANSWERS": str(f), "HACKATHON_NO_BROWSER": "1", "HACKATHON_SHARE": "off", "PYTHONIOENCODING": "utf-8", "SEEN": str(self.seen),
             "HACKATHON_ARTICLE": (self.top / "article.xml" if online else self.top / "missing.xml").as_uri(), "HACKATHON_OPENCODE": f"{sys.executable}|{self.top / 'ai.py'}" if ai else "", **env}
        if not ai:
            e.update(PATH="", HOME=str(self.top), USERPROFILE=str(self.top))
        p = subprocess.run([sys.executable, str(self.d / "kit/menu.py"), *args], cwd=self.top, env=e, capture_output=True, text=True, encoding="utf-8", timeout=300, creationflags=NOWIN)
        assert p.returncode in (0, 1) and "Traceback" not in p.stderr, p.stdout + p.stderr
        return p.stdout

    def mine(self, f):
        return (self.d / "kit/my-work" / f).read_text(encoding="utf-8")


ALONE = ["1.1", "", "t(118) = 1.49", "what", "", "1.2", "", "1.3", *"ynynn", "1", "2.1", *"nccn", "", "2.2", "2.3", "y", "1", "1", "2", "5", *"yyn", "3.1", "", "3.2", *"nyyyyynnnn", "0", "4.1", "", "0"]


class Route(unittest.TestCase):
    def test_the_whole_route_without_an_ai_and_without_internet(self):
        k = Kit()
        before = {p.relative_to(k.d): p.read_bytes() for p in k.d.rglob("*") if p.is_file()}
        out = k.go(ALONE, online=False)
        self.assertIn("Closed.", out)
        self.assertEqual(out.count("(done)"), sum(range(1, 10)), "a step stayed open")
        for text in ("p = .139 (two-sided)", "Write it like this", "could not be fetched", "the program cannot look up the quotes", "You and we agree on 3 of 4"):
            self.assertIn(text, out)
        r = k.mine("MY-RESULTS.txt")
        for text in ("of 5: you 2, the program 2.", "agree on 3 of 4.", "found in the paper: - of 5; points that hold when you looked: 2 of 3 (recorded).", "of 5: you 2, the AI 3 (recorded).", "False alarms: you 1, the program 1."):
            self.assertIn(text, r)
        after = {p.relative_to(k.d): p.read_bytes() for p in k.d.rglob("*") if p.is_file() and "my-work" not in p.parts and "__pycache__" not in p.parts}
        self.assertEqual(before, after, "the menu changed a file outside my-work")

    def test_the_ai_steps_with_a_stand_in(self):
        k = Kit()
        out = k.go(["2.2", "", "2.3", "1", "2", "3", *"yyy", "3.2", "", *"nnnnnynynn", "2", "4.1", "", "0"], ai=True)
        self.assertIn("3 of 4 quotes stand in the paper", out)
        self.assertRegex(out, r"NOT FOUND +They were chosen by chance")
        self.assertIn("## Results", k.mine("dunbar.txt"))
        self.assertIn("F1,188 = 3.37, p = 0.034 & nothing else", k.mine("dunbar.txt"))
        self.assertIn("quotes found in the paper: 3 of 4", k.mine("MY-RESULTS.txt"))
        self.assertEqual([x.split(" | ")[1] for x in k.seen.read_text(encoding="utf-8").splitlines()], ["opencode.json,paper.txt", "opencode.json,paper.txt,plan.txt"], "the AI sees more than it should")

    def test_an_ai_that_fails(self):
        k = Kit()
        out = k.go(["2.2", "", "n", "3.2", "n", *"nnnnnnnnnn", "0", "0"], ai=True, AI_LIMIT="1")
        self.assertIn("its free limit is reached for now", out)
        self.assertEqual(k.mine("ai-paper.txt"), read("kit/recorded/paper-A.txt"))
        self.assertEqual(k.mine("ai-plan.txt"), read("kit/recorded/plan-A.txt"))
        self.assertIn("did not write the file it was asked for", Kit().go(["2.2", "", "n", "0"], ai=True, NO_QUOTES="1"))

    def test_an_answer_that_is_there_is_kept(self):
        k = Kit()
        (k.d / "kit/my-work").mkdir()
        (k.d / "kit/my-work/ai-paper.txt").write_text("1\nQUOTE: People felt better.", encoding="utf-8")
        k.go(["2.2", "y", "0"])
        self.assertIn("People felt better", k.mine("ai-paper.txt"))
        k.go(["2.2", "n", "0"])
        self.assertEqual(k.mine("ai-paper.txt"), read("kit/recorded/paper-A.txt"))
        self.assertIn("This step needs the paper", Kit().go(["2.2", "2.3", "n", "0"], online=False))

    def test_the_quote_search(self):
        page = "The film did raise the pain threshold of the audience. " + "Other words. " * 80 + "We did not test the second claim."
        for q, ok in (("The film did raise the pain threshold", True), ("The film did ... threshold of the audience", True), ("The film ... did not ... raise the pain", False),
                      ("We did not test ... The film did raise", False), ("The film did raise ... the second claim", False), ("the ... pain threshold", False), ("The film did lower the pain threshold", False)):
            self.assertEqual(menu.found(q, page), ok, q)

    def the_recorded_quotes_and_the_key_against_the_real_paper(self):      # becomes a test only with HACKATHON_ONLINE=1, see below
        k = Kit()
        k.go(["2.2", "0"], HACKATHON_ARTICLE=menu.SOURCE)
        k.go(["2.2", "n", "", "0"], ai=True, HACKATHON_ARTICLE=menu.SOURCE)
        paper = k.mine("dunbar.txt")
        for f, n in (("paper-A.txt", 5), ("paper-B.txt", 4)):
            self.assertEqual(sum(menu.found(q, paper) for q in menu.quotes(read("kit/recorded/" + f))), n, f)
        for words in ("solicited separately", "following convention", "F9,113 = 0.08, p = 0.924", "F2,166 = ", "169 participants", "68 participants", "F2,160 = 1.56", "not aware of the alternative or the hypothesis"):
            self.assertTrue(menu.found(words, paper), words)
        for r in ck.read(read("kit/dunbar/results.txt")):
            self.assertIn(menu.plain(r["text"].split(", p")[0]), menu.plain(paper), r["text"])

    def test_steps_in_any_order_and_strange_input(self):
        out = Kit().go(["2.3", "9", "1.3", "perhaps", *"yyyyy", "many", "0", "2.1", "x", "q", "4.1", "", "0"])
        for text in ("step 2.2 gets one", "That is not one of the numbers", "Please type y or n.", "whole number", "Please type one of these letters", "Back to the menu"):
            self.assertIn(text, out)


if os.environ.get("HACKATHON_ONLINE"):      # needs the internet and Europe PMC, so it is not part of the usual run (a skipped test would count as a problem)
    Route.test_the_real_paper = Route.the_recorded_quotes_and_the_key_against_the_real_paper


class Numbers(unittest.TestCase):
    def test_p_values(self):
        for kind, a, b, x, p in (("t", 28, 0, 2.048407, .05), ("F", 2, 57, 3.158843, .05), ("chi2", 1, 0, 3.841459, .05), ("chi2", 3, 0, 7.814728, .05), ("t", 11, 0, 3.105807, .01), ("r", 28, 0, .361007, .05)):
            self.assertAlmostEqual(ck.p_value(kind, a, b, x), p, 5)
        for text, says in (("t(28) = 2.10, p = .045", "fits"), ("t(28) = 2.10, p < .05", "fits"), ("t(28) = 1.50, p < .05", "DOES NOT FIT"), ("t(28) = -2.10, p = .022", "ONE-SIDED?"), ("F(2, 57) = 3.02, p = .028", "DOES NOT FIT, and crosses .05"), ("F(2, 57) = 3.02, p = .100", "DOES NOT FIT"), ("t(28) = 1.50, p > .05", "fits"), ("χ2(1, N = 90) = 3.20, p = .074", "fits")):
            self.assertEqual(ck.read(text)[0]["says"], says, text)

    def test_the_planted_errors_and_nothing_else(self):
        t = read("kit/paper-A.txt")
        flags = {t.splitlines()[r["line"]].strip()[:1]: r["says"] for r in ck.read(t) if r["says"] != "fits"}
        self.assertEqual(flags, {"2": "ONE-SIDED?", "4": "DOES NOT FIT, and crosses .05", "6": "DOES NOT FIT, and crosses .05"})
        self.assertEqual(len(ck.read(t)), 8)
        for a, sa, b, sb, n, t_said in ((431, 41, 412, 44, 60, 2.45), (14.2, 4.1, 13.1, 4.0, 60, 1.49)):
            self.assertIn(f"t(118) = {t_said}", t)
            self.assertAlmostEqual((a - b) / (((sa ** 2 + sb ** 2) / 2) * 2 / n) ** .5, t_said, 2)
        self.assertEqual([round(x / 20, 2) for x in (69, 70)], [3.45, 3.50])
        self.assertFalse(any(round(x / 20, 2) == 3.47 for x in range(20, 141)))
        self.assertEqual(len(menu.PLANTED), 5)
        self.assertEqual(sum(x[2] for x in menu.PLANTED), 2)
        for text in ("p is .123", "p is .026", "148 + 2 = 150", "20 x 3.47 = 69.4", "two-sided p is .083"):
            self.assertIn(text, KEY)

    def test_the_four_flags_in_the_real_paper(self):
        rows = ck.read(read("kit/dunbar/results.txt"))
        flags = {i: ck.three(r["p"]) for i, r in enumerate(rows, 1) if r["says"] != "fits"}
        self.assertEqual((len(rows), flags), (22, {16: "= .997", 19: "= .068", 21: "= .729", 22: "= .039"}))
        self.assertEqual([rows[i - 1]["says"] for i in (16, 19, 21, 22)], ["DOES NOT FIT", "ONE-SIDED?", "DOES NOT FIT", "DOES NOT FIT"])
        self.assertEqual([ck.three(ck.p_value("F", *x)) for x in ((9, 113, .08), (2, 65, .08))], ["= 1.000", "= .923"])
        self.assertEqual((115 + 3 + 68, 160 + 3 + 68, 188 + 2, 233 + 2, 166 + 3), (186, 231, 190, 235, 169))     # people behind the tests, as the key says
        self.assertEqual(set(menu.FLAGS), set(flags))
        for i, p in flags.items():
            self.assertRegex(KEY, rf"\| {i}: {re.escape(rows[i - 1]['text'])} \(page 5\) \| {p[2:]}")
        self.assertIn(f"{ck.p_value('F', 1, 160, .003):.3f}"[1:], KEY)
        self.assertEqual(f"{ck.p_value('F', 1, 233, 4.32) / 2:.4f}", "0.0194")
        self.assertIn(f"{len(rows) - 4} of 22 results fit", read("slides/deck.yaml"))

    def test_the_two_short_tasks(self):
        before, after, key = read("tasks/before.md"), read("tasks/after.md"), read("answers/tasks-key.md")
        for task, flagged in ((before, ("DOES NOT FIT, and crosses .05", "fits", "ONE-SIDED?")), (after, ("DOES NOT FIT, and crosses .05", "ONE-SIDED?"))):
            rows = ck.read(task)
            self.assertEqual(tuple(r["says"] for r in rows), flagged)
            for r in rows:
                if r["says"] != "fits":
                    self.assertIn(f"{r['p']:.3f}"[1:], task)
        for text in ("have 38 degrees of freedom", "need 60 people", "32.7 cannot be a sum", "half of .081 is .04"):
            self.assertIn(text, key)

    def test_plan_and_paper(self):
        plan, paper = read("kit/plan/plan.txt"), read("kit/plan/paper.txt")
        for text in ("mean of five satisfaction items", "Welch's t-test", "an appropriate alternative analysis", "240 participants"):
            self.assertIn(text, plan)
        for text in ("275 people took part", "excluded 26 participants", "and 9 more", "three of the five", "linear regression", "the preregistered target", "We also measured decision difficulty."):
            self.assertIn(text, paper)
        self.assertEqual((275 - 26, 275 - 26 - 9), (249, 240))
        self.assertTrue(all(r["says"] == "fits" for r in ck.read(paper)))


class Texts(unittest.TestCase):
    def test_the_lists_in_the_texts_match_the_menu(self):
        guide = read("LEARN.md")
        for n, title in menu.TITLES.items():
            self.assertIn(f"### Step {n}: {title}", guide)
        for part, _ in menu.STEPS:
            self.assertIn(f"## {part} (", guide)
        self.assertIn(f"> {menu.READ}\n", guide)
        self.assertIn(f"> {menu.COMPARE}\n", guide)
        for f in re.findall(r"`(kit/[\w./-]+\.\w+)`", guide + KEY + read("TEACH.md")):
            self.assertTrue("my-work" in f or (ROOT / f).exists(), f)

    def test_the_guide_does_not_tell_the_answers(self):
        for spoiler in (".123", "3.47", "t(148)", ".068", "249", "F9,113", "three of the five", "result 4"):
            self.assertNotIn(spoiler, read("LEARN.md"))

    def test_no_answer_goes_to_the_ai(self):
        for t in (menu.READ, menu.COMPARE, read("kit/plan/plan.txt"), read("kit/plan/paper.txt")):
            self.assertFalse(re.search(r"planted|deviat|249|differs from the plan", t, re.I))

    def test_the_recorded_answers_say_what_the_key_says(self):
        """kit/recorded/verdicts.json was made by reading: the words that show it, and the counts."""
        v = json.loads(read("kit/recorded/verdicts.json"))
        for f, x in v.items():
            answer = read("kit/recorded/" + f)
            for words in x.get("words", []) + x.get("found", []):
                self.assertIn(words, answer, f)
            if "quotes" in x:
                self.assertEqual(len(menu.quotes(answer)), x["quotes"], f)
                self.assertIn(f"`kit/recorded/{f}`): {x['quotes_found']} of {x['quotes']} quotes", KEY)
            else:
                self.assertRegex(KEY, rf"`kit/recorded/{f}`\)[^*]*{len(x['found'])} of {len(menu.CHANGES)}")

    def test_the_kit_holds_no_text_of_the_article(self):
        for p in ROOT.rglob("*"):
            if p.is_file() and p.suffix in (".txt", ".md", ".py", ".json", ".yaml") and not {"my-work", "dist", "tmp", ".git"} & set(p.relative_to(ROOT).parts):
                self.assertNotIn("Fiction, whether " + "in the form", p.read_text(encoding="utf-8", errors="replace"), p)

    def test_the_lesson_plan_adds_up_and_matches_the_slides(self):
        teach = read("TEACH.md")
        rows = [(int(a), int(b), c) for a, b, c in re.findall(r"^\| (\d+)-(\d+) \| slides? (\d+(?:-\d+)?)", teach, re.M)]
        times = [int(t) for t in re.findall(r"^    time: (\d+) min", read("slides/deck.yaml"), re.M)]
        at, slide = 0, 1
        for a, b, s in rows:
            first, last = (int(x) for x in (s.split("-") * 2)[:2])
            self.assertEqual((a, first, b - a), (at, slide, sum(times[first - 1:last])))
            at, slide = b, last + 1
        self.assertEqual((slide - 1, at), (len(times), 90))
        short = [int(x) for x in re.search(r"That is (\d+) \+ (\d+) \+ (\d+) \+ (\d+)\.", teach).groups()]
        self.assertEqual((short, sum(short)), ([b - a for a, b, _ in rows[2:6]], 50))
        parts = [int(x) for x in re.findall(r"^## Part .*\((\d+) minutes\)", read("LEARN.md"), re.M)]
        self.assertEqual(len(parts), 4)
        self.assertLessEqual(abs(sum(parts) + 6 + 6 - 90), 12, "the times of the parts and the two tasks do not make about 90 minutes")


if __name__ == "__main__":
    unittest.main()
