# Improvement report: generative AI in the UK public sector, a survey of professionals

| | |
|---|---|
| Study | Generative AI is already widespread in the public sector: evidence from a survey of UK public sector professionals |
| Authors | Jonathan Bright, Florence E. Enock, Saba Esnaashari, John Francis, Youmna Hashem and Deborah Morgan, 2025 |
| Version used | The draft of January 2024, https://arxiv.org/abs/2401.01291. The journal version (https://doi.org/10.1145/3700140) was not seen |
| Census score before | 3 of 7: method described in detail; no code or data published |
| Census score after | 4 of 7: code written from the paper, never run on the survey's answers; mark "our code" |
| Date | 23 December 2026 (searches, code, checks, second check) |
| Done by | Claude Opus 5.6 (claude-opus-5-6), one agent for the plan and the code, another for the second check, under the census project's improvement protocol |
| Cost | 3.69 dollars at API list prices: 2.09 for the searches, the code and its checks and 1.60 for the second check and this repository |

## 1. Summary
The draft describes the survey and prints its results, and gives neither the answers nor the code. This folder adds code that goes from the
answers to Table 1, Figures 1 to 3 and most tests in the text, and checks of the printed numbers against each other. **The code has never run on the
authors' answers.** The score moves from 3 to 4 of 7: the method now exists as code. The result was not reproduced.

## 2. What the authors published
The article and its draft, with the survey procedure in Appendix A.1. The draft has no statement on data or code. Places searched on 22 and 23
December 2026 (full list in `out/places.tsv`):

- DataCite, Zenodo, GitHub, Hugging Face, Crossref, OpenAlex, the source of the draft on arXiv: nothing for this study.
- Not seen: the publisher's page and the Turing Institute's page of the study, which refuse scripts; OSF, which gave no answer. The journal
  version may carry a data statement or a supplement.

## 3. What was improved
- **The chain in code** (`code/analysis.R`). One file of answers, laid out as the appendix describes the survey, becomes every number behind
  Table 1 and Figures 1 to 3, and the F and t tests of the text.
- **Open choices as switches.** Six steps the paper leaves open can be changed when the code is run.
- **Targets for a holder of the answers.** `inputs/` holds the printed numbers and `code/compare.R` makes the comparison.
- **Checks of the printed numbers** (`code/printed_checks.py`). They need no answers.

## 4. How it was checked
By the agent that wrote the code, and again by a second agent, which ran everything in a fresh copy, reread the paper and recomputed the
F values with other software.

**The paper's printed numbers against each other** (`out/checks_printed.txt`). These need no answers. They test how the paper's shares are
built, and settle some of the choices of the code. They are not a run on the survey.

| Check | From the printed parts | Printed | Result |
|---|---|---|---|
| Table 1, shares from their counts over 938 | 25 of 25 agree | 25 shares | passed |
| Table 1, groups of profession, age, country and years | each adds to 938 | 938 | passed |
| Users of generative AI, shares by profession turned to people | 207 to 209 | 209 | passed |
| Users of decision-support AI, the same from the labels of Figure 1 | 89 to 96 | 92 | passed |
| Users of perceptive AI, the same | 73 to 80 | 80 | passed |
| People who named ChatGPT, shares by profession turned to people | 132 | 132 | passed |
| F test of ChatGPT by profession, from those counts | 13.39 | 13.4 | passed |
| F test of ChatGPT by gender, from 58 of 296 men and 74 of 634 women | 10.49 | 10.5 | passed |

For ChatGPT in schools the nearest whole count is used, 43 of 220, or 19.55 percent (printed 19.6). The number of men is not printed: 296 is
the one that fits the shares of men and women and the total of 132, if nobody else named ChatGPT.

The two t tests of the text (4.42 and 3.65) could not be checked. The paper does not say which kind of test it uses, on which scale, or how
"I don't know" enters, and the value depends on these. The abstract's 45 percent of people aware of generative AI
in their area of work was not checked either: it is printed without a count.

**The code, on made-up files** (`test/RESULT.txt`): 31 of 31 tests passed. They say nothing about the paper.

- The chain runs from start to end, planted effects come back, and four people counted by hand agree.
- Every output equals a second calculation in Python that shares no code, on three files and for each switch.
- Nine kinds of wrong input and an unknown switch stop the run.
- The comparison script accepts 209 of 938 and refuses two near misses.

No result of the paper was compared with a result of this code: that needs the answers.

## 5. What it does not do
- It does not reproduce or confirm the main result (22.28 percent, 209 of 938). Dividing the two printed counts is arithmetic, not a run.
- It does not make the sample representative. The authors say theirs is not likely to be.
- It leaves out the statement on time in the job "once age differences are taken into account": the paper does not name the method.
- It leaves out the reading of the free-text comments, and the names of systems other than ChatGPT.
- It does not draw the figures. It gives the numbers behind them.

## 6. Choices the paper does not state
Fourteen are listed in `out/choices.tsv`. The ones that matter:

- **Who is a user:** "Yes" to the use question. Everyone else stays in the base. The printed counts settle this.
- **Time with AI (Figure 2):** the reduction is a share of the time spent on administration, and zero for "No" and "Not sure". Not settled.
- **Base of Figure 3:** three statements are asked about the system used most, so the base is people whose only or most used system is
  generative. Not settled.
- **"I don't know" in the statements:** in the middle group, with "neither agree nor disagree". Not settled.
- **t tests:** Welch, on agree or not, users of generative AI against all other respondents. Not settled.

## 7. How to get the data
The authors hold the answers of the 938 respondents. The draft does not say whether they can be shared. The first author's address is on its
first page. Nothing was requested or obtained. No public file can stand in: no public answers of a similar survey were found, and another survey
would measure other people. The repository holds no data.

## 8. How to run it
From the folder `improved/`. R 4.4.0 with no packages; Python 3 with scipy for the tests.

    python3 code/printed_checks.py
    python3 test/run_tests.py
    Rscript code/analysis.R answers.csv result
    Rscript code/compare.R result

The last two need the survey's answers. Their layout is in `improved/README.md`.

## 9. Files
No code or data of the authors was found, so there are no original materials to point to but the paper. In `improved/`:

- `code/`: the analysis, the comparison, the checks of printed numbers.
- `inputs/`: the printed numbers, typed from the paper, and their source.
- `test/`: the maker of the made-up files, the second calculation, the tests and their result.
- `out/`: choices, places searched, checks of printed numbers.
