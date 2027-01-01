# What was tested, and what was not

Version 1.0.0. The zip offered for download has SHA-256: 8a89e98cab146d08c83b03e991a328a578dd7b7d44b433ffab02dc06b437e254

| What | Where | How we know | Result | Date |
|---|---|---|---|---|
| Kit tests: the whole route without an AI, the AI steps with a stand-in, the p values and sums in the key, the quote search | Windows 11, source folder | LOCAL-OS, and STUB for the AI steps | passed | 2027-01-01 |
| The requests of steps 2.2 and 3.2 | Windows 11, OpenCode, requests as the menu sends them, the paper fetched from Europe PMC | REAL-AI: the free AIs named in `kit/recorded/README.txt`, one try each | both did both jobs, in 1 to 3 minutes; 9 of 10 quotes stood in the paper | 2027-01-01 |
| Slides: automatic check; all 15 looked at as pictures | Windows 11, hidden PowerPoint | LOCAL-OS | passed | 2027-01-01 |
| The recorded quotes, and what the key says about the real paper, looked up in the paper from Europe PMC | Windows 11, `HACKATHON_ONLINE=1` | LOCAL-OS | passed: 9 of 10 quotes stand there | 2027-01-01 |
| `LEARN.md` followed by a beginner, with one live AI step | Windows 11, unpacked zip | SIMULATED-LEARNER, on the version before the last corrections | finished; 10 unclear points, 9 corrected, one is named in `TODO.md` | 2027-01-01 |
| Start file, then every check and the whole route without an AI, on the unpacked zip; the AI steps with a stand-in | fresh computers at GitHub: Mac with an Apple chip (macOS 26), Mac with an Intel chip (macOS 15), Windows Server 2025. Python was there already | REAL-OS: the workflow `real-computers.yml`; the same zip | passed on all three | 2027-01-01 |
| An AI step on a Mac | | NOT RUN | | |
| In a class | | NOT RUN: two longer versions were used in classes | | |

STUB: with a stand-in for the AI. STAND-IN: another system playing the part. LOCAL-OS: on the author's own computer.
REAL-OS: on a fresh, real machine. REAL-AI: a real free model did it. SIMULATED-LEARNER: an AI that had only the public
files; it finds missing steps, not confusion. CLASS: used in a class. NOT RUN: not tested.

A second look by another AI model (Claude Sonnet, 2027-01-01, reading only) gave 16 findings; all were corrected.

Not known: whether people learn more with this than without it, and how it works with a screen reader.
A result older than 12 months says little about today's AI services; treat it as not tested.
