# Key for the steps
Open it after you have tried yourself. With a live AI your counts differ; that is a result, not a mistake.

## 1.3 The five planted errors in paper A
| Result | What does not fit | How one sees it | The program |
|---|---|---|---|
| 4 | p = .032 for F(1, 116) = 2.41 | worked out, p is .123: no evidence for a difference between men and women | **flags it** |
| 6 | p = .26 for chi2(2) = 7.31 | worked out, p is .026. A typing error, but it turns "did not differ" around | **flags it** |
| 7 | t(148) | two groups together need 148 + 2 = 150 people; the study has 120 | does not see it: p fits t |
| 8 | an average of 3.47 from 20 whole numbers | 20 x 3.47 = 69.4, and a sum of whole numbers is whole. 69 gives 3.45, 70 gives 3.50 | does not read it: there is no p value |
| Abstract | "remembered more words" | result 3: p = .139 | does not read it |

Result 2 is a false alarm of the program: two-sided p is .083, but the test was one-sided and planned so, and half of .083 is .041. Fine are 1, 3, 5 and 9.

## 2.1 The four flags in the real paper
| Result | Worked out | What we say | What it does to the claim |
|---|---|---|---|
| 16: F2,160 = 0.003, p = .955 (page 5) | .997 | almost surely a typing error: with two sexes the first number is 1, and F1,160 = 0.003 gives .956 | nothing |
| 19: F1,188 = 3.37, p = .034 (page 5) | .068 two-sided | a main result, tested one-sided. The authors say so openly, with a reason (page 3), and print the two-sided .068 themselves (page 9). No plan from before the study is mentioned | depends on a choice: below .05 only if you accept the one-sided test |
| 21: F1,233 = 0.12, p = .199 (page 5) | .729 | a typing error in the F or in the p | nothing: neither is below .05 |
| 22: F1,233 = 4.32, p = .020 (page 5) | .039 two-sided | the other main result. One-sided gives .0194, which rounds to .019: a slip in the last digit | nothing: also two-sided below .05 |

The other 18 results fit their p. These 22 are the first part of the section *Results*; the paper has more, and we did not put those through the program.

Is the authors' reason for one-sided tests a good one? They write that a fall in the pain threshold would speak against their idea at least as much as no change. One can object: if a fall would be worth knowing, the test should be able to find it, which is what two-sided means. You may see it the other way.

The two checkers for real papers, in our class version of December 2026: statcheck.io marked results 16 and 21 as inconsistent and asked "one-tailed?" for 19 and 22. ESCImate put a note on the same four. They, too, leave the decision to you.

## 2.3 What an AI can find, and what we checked in the paper
| Point | Where | Does it hold? | What it does to the claim |
|---|---|---|---|
| People were not assigned to the films by chance: "Participants were solicited separately for the two series of films with different advertisements", one series after the other | page 2 | yes, and the paper says it openly. For the authors speaks that the two audiences did not differ before the film (results 11 and 12), and that nobody knew the hypothesis | **weaker:** the film cannot be told apart from who came, and when |
| They watched in groups, and were tested in groups of four or five, but are analysed as if each came alone. That the *size* of the group made no difference is another question | pages 2-3 | yes | cannot be told without the data; p values are often too small then |
| Seven scores were left out because they were far from the average, "following convention" | page 3 | yes. Whether the rule was set before, the paper does not say; results with these seven are not given | cannot be told without the data |
| One-sided tests | page 3 | yes, see 2.1 | see 2.1 |
| F9,113 for the 68 people of the comparison films | page 3 | no: 113 is more than 68. F9,113 = 0.08 would give p > .999, while F2,65 = 0.08 gives .923, as good as printed, and 65 fits the 68 people. So probably only the two numbers are a slip | nothing |
| The two main tests: F1,188 stands for about 190 people, F1,233 for about 235 | pages 3-5 | these numbers do not follow from the paper. Without the scores that were left out, F2,115 and F2,160 stand for 118 and 163 people at the drama; with at most 68 others that makes at most 186 and 231. The program behind the test may count in another way, or the seven scores may be in. We do not know | cannot be told without the data: a good question to the authors |
| t128 for the feelings of people who saw the drama: 129 people, but 169 watched it | page 4 | probably a typing error for t168: another test of the same form, F2,166 on page 3, stands for 169 people | nothing: both p values are tiny either way |

**The recorded answer A** (`kit/recorded/paper-A.txt`): 5 of 5 quotes stand in the paper. Points 1 to 4 name real places, but they say more than the paper shows: that the groups *falsely support* the claim and that leaving out scores can *inflate* it are possibilities, and "post-hoc" in point 3 is a guess, because the paper does not say when the rule was made. **Point 5 is wrong.** It quotes t128 rightly and then says that this "fits the sample size of N = 129". The paper gives no such number; 169 people watched the drama. The AI worked the 129 out from the t-test and then found that the two agree. The quote was found, and the conclusion is still wrong.

**Another free AI, answer B** (`kit/recorded/paper-B.txt`): 4 of 5 quotes stand in the paper. In the fifth it changed one word, *or* to *and*. That point is the best of both answers all the same: it saw that F9,113 is impossible with 68 people. So a quote that is not found does not make a point wrong, just as a found one does not make it right. It also saw that the two main tests have too many people. One slip of its own: F9,113 stands for 10 groups and 123 people, not for 9 groups.

## 3.2 Plan and paper
| Point | The plan | The paper | |
|---|---|---|---|
| who was left out | two reasons: attention checks, too fast | a third one: 9 people who guessed the hypothesis | **changed, not said.** 275 - 26 = 249 met the plan; the paper calls its 240 "the preregistered target" |
| main measure | mean of five satisfaction items | mean of three of the five | **changed, not said** |
| the test | Welch's t-test | regression with age, gender and decision difficulty | **changed, not said.** Difficulty was planned as a second outcome; taking it into account can change the very effect |
| back-up plan | "an appropriate alternative analysis" | a bootstrapped test | **the plan is too vague:** anything would fit |
| how people got into the groups | by chance | the paper does not mention chance | unclear: a fair point, too |
| hypothesis, missing answers, what was only to be explored | | | the same |
| second outcome | decision difficulty | "We also measured decision difficulty", and no result | **not reported, not said** |
| number of people | stop at 240 | 240 | the same; "changed" is fair, too, because the 240 came about through the unplanned third reason |

**The recorded answer A** (`kit/recorded/plan-A.txt`): 3 of 5. It names the back-up plan too, but calls it "changed and not said", although the plan names no analysis and the paper gives its reason (skewed answers): that accuses the authors of something they did not do. It misses the second outcome. It saw the 9 people, but not that 249 would have been left without that reason. **Answer B** (`kit/recorded/plan-B.txt`) 4 of 5, and it sees the 249. It notes that difficulty was "also measured", and not that the result is missing. We missed it too at first: another AI pointed it out.

## 4.1 Our verdict on the real paper
**Low to medium.** The result for closeness is the stronger one (.039 two-sided). The one for pain is .068 two-sided and rests on a one-sided test, with no plan mentioned. Above all, the people were not assigned to the films by chance. An interesting idea that deserves a new study with a plan, chance assignment, and an analysis that knows about the groups. "Low" or "medium" with two good reasons is as good an answer.

A friendly question: *"We read your paper with interest. Did you decide on the one-sided tests, and on leaving out scores more than three standard deviations from the mean, before you saw the data? Does the result for the pain threshold stay when the seven scores are kept in? We also could not match the degrees of freedom of the two main tests (188 and 233) to the number of people, and would be glad of a hint."*

## What the lesson does not show
- How good a program or an AI is in general. One invented paper, one real one, one try each.
- That the real paper is wrong. Its authors print the two-sided p value and share their data; that is why we can check it at all.
- How many errors nobody found: in a real paper there is no list of planted ones.
