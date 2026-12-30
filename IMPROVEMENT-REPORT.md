# Improvement report: Workers' exposure to AI across development stages

| | |
|---|---|
| Study | Workers' exposure to AI across development stages |
| Authors | Piotr Lewandowski, Karol Madoń and Albert Park, 2025 |
| Version used | IBS Working Paper 02/2025, version of October 2026, https://ibs.org.pl/wp-content/uploads/2025/03/Workers_AI_exposure_across_development_stages_IBS_WP_202502.pdf |
| Census score before | 3 of 6: licensed software, needs Stata. The first score was 2 of 6, given before the package on an author's page was found. The project lead ruled on 22 December 2026 that files on an author's own site count |
| Census score after | 4 of 6. The project lead ruled on 22 December 2026 that the score is 4, because the chain runs and no public edition of the paper prints the numbers of the authors' package. Mark: "our translation" |
| Date | 21 December 2026, second check 22 December 2026 |
| Done by | Claude Opus 5.6 (plan, code, checks, report; second check by a separate run of the same model), under the census project's improvement protocol |
| Cost | 6.65 dollars at API list prices: 3.64 for the code and its checks and 3.01 for the second check |

## 1. Summary
The authors posted their data and code on an author's page, but the code needs Stata, a paid program. This work adds a
Python translation that runs on the posted data and gives the authors' posted exposure of occupations to AI in 108
countries, all 9,467 values. The package belongs to none of the public versions of the paper that were read. The printed
table on who holds the most and least exposed jobs in the version scored is matched in only 4 of 9 numbers.

## 2. What the authors published
- **Replication package**, linked from https://karol-madon.com, dated 29 October 2026: a master file and six Stata
  do-files, the data (a file of 245,100 workers, a file of countries and occupations, employment by country) and the
  authors' result files. No license was found in the package.
- **The page that links the package** names IZA Discussion Paper 18235 beside it, under the title "Workers' AI Exposure
  Across Development Levels". No other version is named there.
- **The paper, in five versions that were read:**
  IBS June 2025 (https://piotr-lewandowski.pl/wp-content/uploads/2025/03/Workers_AI_exposure_across_development_IBS_WP_202502-1.pdf),
  IBS October 2025 (https://ibs.org.pl/wp-content/uploads/2025/03/Workers_AI_exposure_across_development_IBS_WP_202502.pdf),
  IZA Discussion Paper 18235, October 2025 (https://docs.iza.org/dp18235.pdf),
  ADB Economics Working Paper 836, January 2026
  (https://www.adb.org/sites/default/files/publication/1117036/ewp-836-workers-exposure-artificial-intelligence.pdf) and
  IBS October 2026, the one scored. None prints the package's main tables. Section 4 says what each one shares with it.
- **Not read:** Ruhr Economic Papers 1183 (2025). Its listing carries the abstract of October 2025.
- The do-files name "Supplementary Materials" and a submission, and most result files are dated May and June 2026. So the
  package was probably made for a journal version between January and October 2026 (our inference). Web searches on 21 and
  22 December 2026 found no such version.
- Earlier searches (12 to 15 December 2026) of Zenodo, GitHub, OSF, Harvard Dataverse and Hugging Face found nothing.

## 3. What was improved
All code is in `code/`.

- `exposures.py` estimates the eight prediction models and fills in the exposure of 8 broad and 37 detailed occupation
  groups for every country. This is the main output (Figure 2 of the paper).
- `global_distribution.py` joins the exposures with employment and gives the shares of the most and least exposed jobs.
- `drivers.py` estimates what goes with higher exposure among workers, and the shares of the variance between countries.
- `question_weights.py` estimates how each survey question weighs on each ability, for the two United States files.
- `read_figure2.py` reads the points drawn in Figure 2 of the paper. `make_checks.py` compares everything.

## 4. How it was checked
**Against the authors' posted result files.** Numbers are compared at the printed digits.

| Result | Equal |
|---|---|
| Exposure of occupations, 211 country-rounds (main output) | 9,467 of 9,467 |
| Prediction models, Table S9 | 62 of 62 coefficients and errors |
| Most and least exposed jobs, Table 1 | 9 of 9 |
| Shares of the variance between countries, Table S7 | 56 of 56 |
| Question weights, Tables S10 to S21 | 1,551 of 1,551 coefficients and errors |
| Correlates of exposure, Table S6 | **96 of 290 coefficients, 242 of 290 errors** |

Table S6 falls short. The largest difference in a coefficient is 0.012, against a standard error of 0.18. The stars, the
observations and the R-squared all agree. The authors' code averages over ten literacy scores per worker, and the posted
file holds only the tenth. Two facts point to this as the cause. Column 4 of Table S6 is the same regression as the one
behind the first column of Table S7, where the authors' code uses the tenth score alone, and there every share agrees. And
the authors' errors on literacy are larger than ours in 10 of 12 cases, as an average over several scores would give. The
average itself cannot be computed from the posted file.

**Against the version of the paper that was scored: not matched.**

| Share of jobs, percent | Paper, Table 5 | This work | Within 4 percent |
|---|---|---|---|
| Most exposed: low and lower-middle, upper-middle, high income | 26.3, 23.7, 50.0 | 27.9, 22.1, 50.0 | no, no, yes |
| Least exposed: same groups | 65.6, 28.4, 6.0 | 58.7, 31.4, 9.9 | no, no, no |
| All jobs: same groups | 41.5, 34.0, 24.5 | 41.5, 34.0, 24.6 | yes, yes, yes |

- **Figure 2.** The drawn points and our values rank countries almost alike (correlations of 0.97 to 0.998), but few are
  equal: 35 of 312 paired points of the first survey round are within 0.01. The median difference there is 0.04.
- **Why.** The paper draws 29 second-round countries besides the United States. The package has survey values for 19, and
  its prediction models use other variables than the paper's Table 4.
- **Variance shares (Table 7, first row): 1 of 7 within 4 percent.** Computer use explains 35 percent here and 41 percent
  in the paper.
- **Correlation with the index of Felten et al.: 0.90 in both.**

**Which version the package belongs to** (`code/compare_editions.py`, results in `out/editions.txt`).

| | IBS June 2025 | IBS and IZA October 2025 | ADB January 2026 | IBS October 2026 (scored) |
|---|---|---|---|---|
| Most and least exposed jobs, within 4 percent | 2 of 9 | 2 of 9 | 2 of 9 | 4 of 9 |
| Question weights, PIAAC, rows equal | 31 of 434 | **434 of 434** | no such table in the file | 128 of 434 |
| Question weights, STEP, rows equal | 0 of 270 | 179 of 270 | no such table in the file | 0 of 270 |
| Variance shares, within 4 percent | 10 of 49 | 4 of 49 | 4 of 49 | 5 of 42 |
| Countries with employment data (99 in the package) | not compared | 94 | 94 | 99 in section 3, 94 in the conclusions |

A row is a line of two or more numbers printed in the same order. The two high-income groups of the older versions are
added up for the first line. The STEP rows that agree in October 2025 are mostly standard errors. That version also draws the
same number of countries as the package in each group: 49 in the first round, 18 in the second and 87 to 89 predicted
(Figure 7, PDF pages 24 and 25 of the IZA file). But the exposures drawn there are not the package's: 101 of 895 paired
points are within 0.01. So the package shares its PIAAC weights with October 2025 and its employment data with October 2026,
and its main output with neither.

**What each reading gives, and the ruling.**
- The version scored (IBS, October 2026) taken as the published result: the run gives 4 of 9 numbers of Table 5. This
  reading gives 4 of 6.
- The version the author's page names beside the package (IZA, October 2025) taken as the published result: the run gives
  2 of 9 numbers of its Table 7. This reading gives 4 of 6.
- The authors' posted result files taken as the published result: all 9,467 exposures and the 9 shares are equal. No public
  paper that was read prints these numbers. This reading gives 5 of 6.

The project lead ruled on 22 December 2026 that the score is 4 of 6. The reason: the chain runs, and no public edition of
the paper prints the numbers of the authors' package, so the posted result files cannot stand as the published result.

**Other checks.**
- A run from an empty folder gave the same 11 files (five of them compared by checksum, because the repository does not hold them: section 7).
- A standard statistics library gave the same estimates and errors for one model of Table S9 and one column of Table S6.
- The survey exposures by country and occupation, which no posted script builds, equal weighted means of the worker file
  in 544 of 552 cases. The other 8 are China's second round, which is not in the worker file.
- Second check, 22 December 2026: the do-files were read again beside the translation (weights, clustered errors, missing
  values, omitted terms). No error was found in the code, and a new run gave the same files. Without the survey weights
  Table S7 agrees in 0 of 56 numbers, so the comparison does react to an error.
- One error of the translation was found by the comparison and fixed: Germany's second round has survey values but is
  labelled as predicted, and the first draft overwrote its eight values.

## 5. What it does not do
- It does not reproduce the version of the paper that was scored. The data behind that version are not posted.
- It does not start from the raw surveys. The package has the authors' prepared worker file, with the exposure score of
  each worker already in it, and no script that computes the score. A trial from the question weights comes close
  (correlations of 0.987 or more in each country with the matching survey), but does not equal it.
- It does not translate the drawing code or the numbers behind Figures S3 to S8.
- Stata itself was not run.

## 6. Choices the paper does not state
All are in `out/choices.tsv`. The ones that matter most:

- **Occupation effects.** The posted worker file has 4 of the 36 columns the authors' code calls. The other 32 were built
  from the occupation code. Run as posted, the do-file could not give the authors' Tables S6 and S7.
- **Low-income countries.** Nepal, Senegal and Tanzania have exposures and employment, but the authors' code leaves them
  out of the table of most and least exposed jobs. This is kept.
- **Literacy.** One score per worker is used, the only one posted.
- **Match rule.** The scores have their zero at the United States average, so 4 percent of a score means little. The
  scores must be equal, and the 4 percent rule is applied to the table of shares.

## 7. How to get the data
The package is public and needs no sign-in: the link "Replication package (ZIP)" on https://karol-madon.com. Put the data
files in `inputs/data/` and the result files in `inputs/authors_output/`. The list, with checksums, is in
`inputs/SOURCES.tsv`. The raw surveys (PIAAC, STEP and the China Urban Labor Survey) are held by the OECD, the World Bank
and the Chinese Academy of Social Sciences. They were not requested. No license was found for the package, so none of its
files is kept here. Five of our result files repeat values of the package row by row and are left out too:
`out/exposures.csv`, `out/us_occupations.csv`, `out/table_s9.csv`, `out/table_s7.csv` and `out/question_weights.csv`.
`run_all.sh` writes them again from the downloaded package, and `test/withheld.sha256` holds their checksums. The versions
of the paper are not kept either: the addresses are in section 2. Every script that needs a file that is not here stops and
says in one line which file is missing and where to get it.

## 8. How to run it
Python 3 with pandas, numpy, scipy and openpyxl (PyMuPDF to read Figure 2, statsmodels for the second check). Run with
Python 3.11.11, pandas 2.2.3, numpy 1.26.4, scipy 1.13.1 and statsmodels 0.14.6. It takes under a minute.

From the folder `improved/`, with the package files in `inputs/data/` and `inputs/authors_output/`:

```
sh run_all.sh
PAPER_PDF="<the working paper>.pdf" sh run_all.sh
sh test/run_from_empty.sh
python3 test/second_check.py
python3 -I code/compare_editions.py <folder with the versions of the paper>
```

The second command also reads Figure 2 again. The test copies the code to an empty folder, runs everything there and
compares the results with `out/` (and with `test/withheld.sha256` for the five files of section 7). It takes the folder of
the package files as an argument if they are kept elsewhere: `sh test/run_from_empty.sh <folder with data/ and
authors_output/>`. The last two commands need the results of the first. The last one needs the five PDFs of section 2,
under the names listed at the top of the script.

## 9. Files
- No original materials are kept here: the authors' package and the versions of the paper are at the addresses in
  sections 2 and 7.
- Top folder: `README.md`, this report and `.gitignore`.
- improved/ (the files of this work): `README.md`; `run_all.sh`; `code/`, the scripts; `out/`, the results, the choices and
  the checks (without the five files named in section 7); `test/`, the two tests, the result of the test and the checksums
  of those five files; `inputs/SOURCES.tsv`, the files to download, and `inputs/paper_numbers.csv`, the numbers of the paper
  used in the checks.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 4 of 6, does not change.
