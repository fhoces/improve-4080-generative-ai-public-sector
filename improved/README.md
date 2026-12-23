# Generative AI in the UK public sector (Bright and others): code for the survey's results

Code written from the paper that turns the answers of the survey into Table 1, the numbers behind Figures 1 to 3 and the tests in the text.
**It has never run on the authors' answers**, which are not published. Details: [IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

Paper: Bright, Enock, Esnaashari, Francis, Hashem and Morgan, "Generative AI is already widespread in the public sector", draft of January 2024,
https://arxiv.org/abs/2401.01291; journal version of 2025, https://doi.org/10.1145/3700140 (not seen).

## What each file does
- `code/analysis.R`: from `answers.csv` to `results.csv`, one line per number (item, group, value, base).
- `code/compare.R`: puts `results.csv` beside the printed numbers and says whether the main output matches.
- `code/printed_checks.py`: checks the paper's printed numbers against each other. Needs no answers. Output `out/checks_printed.txt`.
- `inputs/printed_targets.csv`: the printed numbers, each with its place in the paper.
- `test/`: made-up files, a second calculation in Python, the tests. `test/RESULT.txt` holds passed or failed only.
- `out/`: choices, places searched, checks.

## How to run
R 4.4.0 (no packages); Python 3 with scipy for the tests.

    python3 code/printed_checks.py
    python3 test/run_tests.py
    Rscript code/analysis.R answers.csv result
    Rscript code/compare.R result

Switches of `analysis.R`, default first: `--dk=middle|drop`, `--fig3=most_used|all_users`, `--admin=relative|points|yes_only`,
`--ttest=welch|equal`, `--t_on=share|scale`, `--years=left|right`. What each means: `out/choices.tsv`.

## Layout of answers.csv
One line per person who completed the survey and passed its attention check (938 in the paper), UTF-8, empty when the question was not asked. The script stops when an answer is unknown or misplaced.

| Column | Values |
|---|---|
| id | unique |
| gender | Male, Female, or anything else |
| age | a number from 18, or the group as in Table 1 (Under 30, 30-34, 35-39, 40-44, 45-49, 50-59, 60 and over) |
| years | years in the profession, a number |
| country | England, Scotland, Wales, Northern Ireland |
| profession | NHS, Schools, Universities, Social Care, Emergency Services |
| aware_perc, aware_dec, aware_gen | Yes, No, I don't know (perceptive, decision-support, generative AI) |
| use_perc, use_dec, use_gen | the same; only for people aware of that type |
| name_gen, freq_gen | name typed (may be empty); Daily, Weekly, Every month, Only once or twice before; users of generative AI |
| guidance, trust | five steps from Strongly agree to Strongly disagree, or I don't know; users of generative AI |
| most_used | Perceptive, Decision support, Generative; users of more than one type |
| understand, productivity, risks, accountable | the same scale; users of any type |
| admin_share | 0 to 100 |
| can_reduce, reduce_by | Yes, No, Not sure; 0 to 100 for people who answered Yes |
| replace, missing_out, optimistic | the same scale; everyone |
| chatgpt_coded (optional) | 1 or 0, when names were coded by hand |

## How to get the answers
The authors hold them. The draft does not say whether they can be shared. The first author's address is on its first page.
