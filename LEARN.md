# Error-checking: work through it alone

At the end you have: a count of which errors you, a program and an AI found; a verdict on a real paper, with the two findings that decide it; and one rule for the next time something looks wrong. In a class it takes 90 minutes. Alone, allow two hours, more if you have never read a paper with statistics (an estimate: nobody has timed it yet); setting up a free AI comes on top. You can stop after any part and continue another day.

## Before you start
1. If this is still inside the zip: unpack the whole zip first (right-click > *Extract All* on Windows, double-click on a Mac), best in Documents.
2. Do the task in `tasks/before.docx` (6 minutes, no help). Write your answers on paper. You do a similar one at the end. It is feedback for yourself, not a test.
3. Double-click `START-WINDOWS.cmd` or `START-MAC.command`. It opens this guide and a window with a menu: you type the number of a step. The first time a page also asks whether the kit may tell us, without your name, what worked and what did not; answer as you like, nothing is sent without your yes. If this computer has the helper program `uv`, the first start may download Python with it; otherwise nothing is installed. If your computer warns you: on Windows choose *More info > Run anyway*; on a Mac open *System Settings > Privacy & Security* and choose *Open Anyway*. If it still does not start, go on here: every step has a way *Without the menu*.
4. Your notes are in `kit/MY-NOTES.txt`. Everything that the menu or an AI makes for you is in the folder `kit/my-work`.

### Words you will meet
| Word | Meaning |
|---|---|
| test result | a line such as t(118) = 2.45, p = .016. From the letter and the numbers before *p*, anybody can work out *p* again |
| p value, and .05 | how often chance alone would give a difference at least this large. Below .05 most papers call it *significant*, that is, they say there is a difference |
| t, F, r, chi2 | four kinds of test: of two averages, of two or more averages, of a relation between two numbers, of counts |
| degrees of freedom | the numbers in the brackets. They follow from the number of people: a t-test of two groups of 60 has 118, that is 120 minus 2. One group measured twice: the people minus 1. An F test has two: first the number of groups minus 1, then one that is a little smaller than the number of people |
| M, SD | the average, and how far people typically lie from it |
| one-sided test | a test that looks for a difference in one direction only. Its p is half the usual one. Fair when the direction was fixed before anybody saw the data |
| flag | a mark that says: look here |
| false alarm | something called an error that is none |
| plan (preregistration) | what researchers write down and put away before they collect data |

## The free AI: get it, open it, change it
It is optional: for every step the kit also has an answer that a free AI really gave earlier.
1. **Get it:** OpenCode is free, https://opencode.ai. Its own free models needed no account when we last looked (1 January 2027); such offers change. **Never enter a bank card.** If a page asks for one, close it.
2. **Open it:** you need not. When OpenCode is installed, the menu sends the requests and shows you the answers. The AI works in a folder that holds only the files of its job, not the answers.
3. **It stops, is silent for five minutes, or says that a limit is reached:** the menu says so and offers another free model.
4. **Still nothing after ten minutes:** answer *n*. You then go on with the recorded answer. It counts the same.

Give a free AI only published papers: it may keep what you send.

## Part 1: Numbers that do not fit (20 minutes)
*Serves: O1*

**Finish line:** you know which of five planted errors a program can see, and which it cannot.

### Step 1.1: Look for errors yourself
**Do this:** choose 1.1 in the menu. First write three guesses in your notes:
- A short, invented paper holds five planted errors. How many will you find, and how many a program that works out p values again?
- We took 22 test results from a real paper. How many will the program flag?
- An AI quotes that paper word for word. How many of 10 quotes will really stand there?

Then read `kit/paper-A.txt` for ten minutes, without an AI. Compare the numbers with each other, and the words with the numbers. To get a p value, type a test result into the menu.

**You should see:** your list in `kit/MY-NOTES.txt`.

**Without the menu:** open `kit/paper-A.txt` with a text editor. For a p value, look for *p value calculator* on the internet.

### Step 1.2: Let a program check the numbers
**Do this:** choose 1.2. The program works out every p value from the test result next to it. Look up each flag in the paper: is it an error?

**You should see:** nine numbered results in the paper, eight of them read by the program, three flagged.

**Without the menu:** paste the results into https://statcheck.io or https://escimate.app, two free checkers for real papers. They know more ways to write a result than our small program.

### Step 1.3: Count who found what
**Do this:** choose 1.3. It names the five planted errors. Say for each whether you found it.

**You should see:** one line: how many of the five you found and how many the program, each with the false alarms.

**Without the menu:** count on paper, with the list in `answers/steps-key.docx` under 1.3.

**Check yourself:** The program flags nothing in a paper. What do you know now? *Answer first; what we say is at the end of this guide.*

## Part 2: A real paper (32 minutes)
*Serves: O1, O2*

**Finish line:** you know what each flag and three points of an AI do to the claim of a real paper.

### Step 2.1: Flags: what do they do to the claim?
The paper asks whether an emotional film raises the pain threshold, a sign of the body's own painkillers, and makes people feel closer to their group. It is open to everyone: https://doi.org/10.1098/rsos.160288 (Dunbar and colleagues, 2016).

**Do this:** choose 2.1, and open the paper next to it. The program checks the first 22 test results of its section *Results*. For each flag, find the sentence in the paper and decide what it does to the claim: nothing, or it gets weaker or depends on a choice, or you cannot tell.

**You should see:** most results fit, a few are flagged, and after each decision you see ours with the reason. You may disagree; write down why.

**Without the menu:** compare `kit/dunbar/results.txt` with the paper. Our reasons are in `answers/steps-key.docx` under 2.1.

### Step 2.2: Let an AI read the whole paper
**Do this:** choose 2.2. The menu fetches the free text of the paper from Europe PMC, the public library of medical articles, to your computer, and gives it to an AI. It takes 1 to 5 minutes.

**Ask the AI:** the menu sends this request. With another AI, paste it, add the paper, save the answer as `kit/my-work/ai-paper.txt`, and choose 2.2: the menu then uses it.
> Read paper.txt, a published experiment, completely. Look only at what a calculation of p values cannot see. For each of these five points write what you find into answer.txt: 1 how people got into the groups; 2 whether people were tested together, and whether the analysis takes that into account; 3 who was left out, by which rule, and whether the rule was set before; 4 one-sided tests, and how the authors justify them; 5 whether the numbers in the brackets of the tests (degrees of freedom) fit the number of people. Give for each point one line that starts with QUOTE: and holds one sentence or test result, copied word for word from paper.txt, and then one or two lines: is it a problem, and what does it do to the main claim? If something is fine, say so. Do not guess at motives. Use only paper.txt, not the web.

**You should see:** five points in `kit/my-work/ai-paper.txt`, each with a quote.

**Without the AI:** answer *n*, or open `kit/recorded/paper-A.txt`. It is a real answer of a free AI from January 2027.

### Step 2.3: Check the AI, quote by quote
**Do this:** choose 2.3. The program looks for each quote in the paper. Then choose three points and read those places yourself: two that matter most for the claim, and one that the AI calls fine.

**You should see:** FOUND or NOT FOUND for each quote, and your count of the points that hold.

**Without the menu:** search for the quotes in the paper (Ctrl+F, on a Mac Cmd+F). The points that we checked are in `answers/steps-key.docx` under 2.3. What another free AI answered is in `kit/recorded/paper-B.txt`.

**Check yourself:** Every quote of the AI was found. Is the AI right, then? *Answer first; what we say is at the end of this guide.*

## Part 3: The plan and the paper (16 minutes)
*Serves: O2, O3*

**Finish line:** you can say what changed between a plan and a paper, and whether the reader was told.

### Step 3.1: Compare them yourself
**Do this:** choose 3.1. An invented study has a plan, written before the data, and a paper. Ten minutes, no AI: what was done in another way? Do the numbers of people add up? Is a part of the plan so vague that anything would fit?

**You should see:** your list in `kit/MY-NOTES.txt`.

**Without the menu:** open `kit/plan/plan.txt` and `kit/plan/paper.txt` side by side.

### Step 3.2: Let an AI compare, and count
**Do this:** choose 3.2, and look up every other point that the AI calls changed.

**Ask the AI:** the menu sends this request with the two files. It tells the AI where to look; you had to find the places yourself.
> plan.txt is the plan that the authors wrote before the study, paper.txt is their paper. Compare them point by point: hypotheses, number of people, who is left out (check that the numbers add up), missing answers, the main measure and how it is scored, the test, the back-up plan, what was only to be explored. Write into answer.txt, one line per point: what the plan says, what the paper says, and one of these: SAME, CHANGED AND SAID SO, CHANGED AND NOT SAID, PLAN TOO VAGUE. Judge the meaning, not the wording. Use only these two files.

**You should see:** one line with three numbers: you, the AI, and other points to look at. An AI can name a place and still judge it wrongly; that does not count as found.

**Without the AI:** answer *n*, or open `kit/recorded/plan-A.txt`.

**Without the menu:** count with the list in `answers/steps-key.docx` under 3.2.

**Check yourself:** A paper says: "Unlike our plan, we left out three people under 18, because our permission did not cover them." Is that a problem? *Answer first; what we say is at the end of this guide.*

## Part 4: Say it well (6 minutes)
*Serves: O3*

**Finish line:** a verdict with two reasons, and a question that the authors would like to answer.

### Step 4.1: Your verdict, and a friendly question
**Do this:** choose 4.1. Write how well the real paper supports its claim, which two findings decide that, one friendly question to its authors, and your own rule for the next flag. It is an exercise: do not send the question.

**You should see:** your results in `kit/my-work/MY-RESULTS.txt`, and your words in `kit/MY-NOTES.txt`.

**Without the menu:** write all of it into your notes. Our answer is in `answers/steps-key.docx` under 4.1.

**Check yourself:** You found a wrong number in a paper. What does it say about the authors? *Answer first; what we say is at the end of this guide.*

## Where was the AI wrong, and how did you know?
Write down one thing the AI got wrong, missed or overstated, and what you opened to find out. You found nothing? Write down what you checked, and how.
Then do `tasks/after.docx` and compare your points with `answers/tasks-key.docx`.

## Your own idea
- **Your own paper.** Run its results through https://statcheck.io, and ask an AI with the request of step 2.2. Published papers only, unless the AI runs on your own computer. Before you call something an error: work it out by hand, read the method, and ask a second person. Then write to the authors, and give them time, before you say anything in public.
- **The next paper you read.** Count: how many results, how many flags, how many that matter for the claim?
- **Ask the AI twice,** or two AIs. Which points come back every time?
- **Improve the program.** `kit/checker.py` reads t, F, r and chi-square. Ask the AI to add another test, or a check of averages of whole numbers, and test it with numbers that you know.

## Check yourself: what we say
**Step 1.3.** The program flags nothing in a paper. What do you know now? The usual wrong answer is "the statistics are right", because the program checked every line. You know that each p fits the result next to it. Whether the result fits the number of people, the method or the abstract, nobody has checked yet.

**Step 2.3.** Every quote of the AI was found. Is the AI right, then? The usual wrong answer is "yes, it has proof". A found quote shows that the words are there. Whether they mean what the AI says, and whether it matters for the claim, is a second question, and only reading answers it.

**Step 3.2.** A paper says: "Unlike our plan, we left out three people under 18, because our permission did not cover them." Is that a problem? The usual wrong answer is "yes, they changed the plan". Plans may change. What counts is that the reader is told, and can judge the reason.

**Step 4.1.** You found a wrong number in a paper. What does it say about the authors? The usual wrong answer is "they cheated", because a wrong number looks like a trace. Most wrong numbers are slips of typing or copying, and the paper cannot tell you which. So ask about the number, not about the person.

## If something goes wrong
| You see | Do this |
|---|---|
| The AI stops, or says a limit is reached | The menu offers another free model. Or answer *n*: you go on with the recorded answer |
| *The text of the paper could not be fetched* | Is the computer online? Go on with the recorded answer, and open the paper in your browser |
| A quote is NOT FOUND | The AI may have shortened or changed it. Search for three of its words in the paper |
| *A file could not be read or written* | Close the file in the other program, and choose the step again |
