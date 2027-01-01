# Error-checking: teach it

## Prepare
A week before: do it once yourself with `LEARN.docx`; send learners the zip and ask them to open the start file at home. Learners who want to use a free AI install OpenCode at home too.
The morning itself: open the start file on the classroom network and choose 2.2, to see whether the paper can be fetched and whether the free AIs answer today. Print `tasks/before.docx` and `tasks/after.docx`, and the real paper if you like: https://doi.org/10.1098/rsos.160288 is free for everyone. Open `slides/deck.pptx`.

Say at the start, and again in Part 2: we look at numbers, not at people. Most wrong numbers are slips. The authors of the real paper report their choices openly and share their data, which is why it can be checked.

## Minute plan
90 minutes. The slides stand in the order of the plan.

| Minutes | What | Checkpoint | If late |
|---|---|---|---|
| 0-6 | slide 1, `tasks/before`, silent | the paper is filled in | hand it out the day before |
| 6-10 | slides 2-4: the question, goals, guesses | everyone has written guesses | skip slide 3 |
| 10-22 | slide 5: step 1.1, alone, no AI | two or three errors on most lists | 8 minutes |
| 22-30 | slides 6-7: steps 1.2 and 1.3, who saw what | "it checks p values, nothing else" | |
| 30-46 | slides 8-9: step 2.1, the flag that matters | everyone has read the sentence about one-sided tests | results 16 and 19 only |
| 46-60 | slides 10-11: steps 2.2 and 2.3, the vote | three points looked up in the paper | recorded answer (*n* in step 2.2) |
| 60-77 | slides 12-13: Part 3 | the 249 people | 6 minutes for step 3.1 |
| 77-82 | slide 14: step 4.1 | one verdict with two reasons | as homework |
| 82-90 | slide 15: `tasks/after`, reflection | one thing checked, and how | reflection as homework |

## When the AI or the network fails
A whole class shares one internet address, so a free AI can stop for everyone at once. The menu then offers another free model, and *n* gives a recorded answer: a real answer of a free AI, with its mistakes. Without internet the program cannot look up the quotes; then hand out the printed paper, or do that step together: `kit/recorded/paper-A.txt` on the screen, and the paper in hand.
More than 10 minutes stuck: go on with the recorded answer.

## Answers
Everything is in `answers/`, and learners have it too: `tasks-key.docx` for the two short tasks, `steps-key.docx` for the steps, with the page of each place in the real paper.
Four wrong beliefs to listen for:
- "The program found nothing, so the paper is right." Ask: what did it check?
- "A flag is an error." Result 2 of the invented paper is a good example.
- "The AI quotes the paper, so it is right." In the recorded answer A every quote is there, and point 5 is still wrong. In answer B one quote has a changed word, and the point is right.
- "They cheated." Ask: what else could explain it? And: what would you ask them?

Somebody will defend the one-sided test of the real paper, and somebody will attack it. Let them: the key gives both sides.

## Assessment
Points for reasons and for checks that were written down, not for finding everything.
- **The two short tasks:** up to 5 points each, never below 0, scored with `answers/tasks-key.docx`.
- **The verdict in Part 4:** 1 point for each of two findings with its page, 1 point for saying what they do to the claim, 1 point for a question that asks about decisions and not about motives.
- **The reflection:** 1 point for one thing the AI got wrong, or one point that was checked, 1 point for how it was checked. "I found no error in the AI here, and I checked this" earns both when it is true.
- **Nothing handed in** is written down as missing, not as 0.

Learners hand in the two papers, `kit/MY-NOTES.txt` and `kit/my-work/MY-RESULTS.txt`. The key is in their zip too, so use the points as feedback, not as a grade; the tasks are too short to compare people or classes.

## Use it again
Rename or delete the folder `kit/my-work`; the menu then starts with nothing done.

## Make it shorter or change it
50 minutes: Parts 1 and 2 without slides 2 to 4, and both short tasks at home. That is 12 + 8 + 16 + 14.
A longer class: everyone runs the results of a paper from their own field through https://statcheck.io and https://escimate.app, and asks an AI with the request of step 2.2. Published papers only. If somebody finds a real error, decide together whether and how to write to the authors.
Another invented paper: change `kit/paper-A.txt`, then the list in `kit/menu.py`, and the key. Ask an AI to do it with you and to run the tests.

## Five questions after class
Your answers improve the next version. Please open an issue with them; name no learners.
1. Where did learners get stuck, and what did the screen say?
2. Which step took much longer or shorter than planned?
3. What did they misunderstand?
4. What did you skip or change?
5. What would you do differently next time?
