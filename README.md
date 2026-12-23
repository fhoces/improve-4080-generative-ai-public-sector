# Improvement of "Generative AI is already widespread in the public sector: evidence from a survey of UK public sector professionals" (Bright, Enock, Esnaashari, Francis, Hashem and Morgan)

Digital Government: Research and Practice 6(1), 2025. The version used is the draft of January 2024 on arXiv.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: code in R, written from the paper
by the census project, that turns the answers of the survey into the paper's table of respondents, the numbers behind its three figures and its
tests. **The code has never run on the survey's answers, which are not published.** Everything is in `improved/`. It holds none of the authors'
materials and no survey data.

## Where to get the original materials

- **The paper**: draft, https://arxiv.org/abs/2401.01291; journal version, https://doi.org/10.1145/3700140 (not seen). No code or data
  was found. Section 2 of the report lists the places searched.
- **The answers of the 938 respondents**: held by the authors. The draft does not say whether they can be shared.

## Running

R 4.4.0 with no packages; Python 3 with scipy for the tests. From `improved/`:

    python3 code/printed_checks.py                  # the paper's printed numbers against each other
    python3 test/run_tests.py                       # tests on made-up files, under a minute
    Rscript code/analysis.R answers.csv result      # needs the survey's answers
    Rscript code/compare.R result                   # result against the printed numbers

The layout of `answers.csv` is in [improved/README.md](improved/README.md).
