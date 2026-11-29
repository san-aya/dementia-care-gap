# Check E (KLoSA): verification report

Re-run on 29 November 2026 from the original KLoSA public-use files (`str05_e.dta` to `str09_e.dta`, waves 5–9, 2014–2022). Revised the same day after a review of the code.

## 1. Reproduction

A clean run of the original script on the original files reproduced all six saved output files byte for byte, using newer library versions than the original run (pandas 3.0.5, statsmodels 0.15.0, NumPy 2.5.3).

The review below led to two corrections in `check_e.py` (Section 5) and one addition, the applicants-only comparison (Section 4, now columns 8–9 of Table D1). After them, every earlier result is unchanged; only the label of column (4), its confidence interval (−10.4 to −1.0, previously −10.5 to −1.0) and two intermediate sample-flow counts differ.

These are the author's own checks. An independent replication needs someone else to download KLoSA and run the script.

## 2. Variable definitions

All codes were checked against the value labels stored in the `.dta` files, the wave 9 codebook and the KLoSA user guide.

| Variable in the analysis | KLoSA items | Definition |
|---|---|---|
| Need score (0–34) | `C201`–`C208` (ADL: dressing to grooming), `C209`–`C214` (IADL: chores to shopping), `C215`–`C217` (managing money, using the phone, taking medication) | Each item: 1 "no help needed" = 0; 3 "help to some extent" = 1; 5 "help in every respect" = 2. Summed over all 17 items; missing if any item is unanswered. |
| Family care hours a week | `C218_01`–`C218_05` (helper's relationship), `C219_*` (days a month), `C220_*` (hours a day) | Codes 2–50: spouse, parents, parents-in-law, children, siblings, in-laws, grandchildren, other relatives. Hours = days × hours ÷ (52/12), summed over up to five helpers. |
| Formal care hours a week | same items | Codes 53 "publicly provided helper" and 54 "personally hired helper". |
| Not counted as either | same items | 52 "voluntary worker" (21 helper entries), 55 "others" (85), −9 "don't know" (3); 56 "no one helped", 57 "no one cared". |
| Current LTCI use | `C320n` | 1 "Yes, I am currently using it" = 1; otherwise 0. Asked only of people who applied for LTCI (Section 4). |
| Cognitive support grade | `C325n` | Code 6. Reported in 11 respondent-wave observations of 11 people, all LTCI users. |
| Diagnosed dementia; mild cognitive impairment (waves 7–9) | `chronic_m` (derived by KLoSA from the raw item `Cadd_01`) | Code 1 = dementia; code 3 = mild cognitive impairment; code 5 = no. Two separate indicators, used only in column (4). |
| Female; married; age | `gender1`; `marital`; `A002_age` | 5 = female; 1 = married or living with a partner; age as recorded. |
| Household income | `hhinc` | log(1 + income). |
| Weight | `wgt_c` | KLoSA cross-sectional weight, used only in column (5). |

## 3. Missing-value handling

| Situation | Rule | Observations affected |
|---|---|---|
| Any of the 17 need items is −9 "don't know", −8 "refused" or blank | Need score missing; observation dropped at the first selection step | 1 among those needing help |
| A family or formal helper listed with days or hours missing or negative | Observation dropped, not set to zero | 6 |
| A helper whose relationship is −9 "don't know" | That helper's hours are not counted as family or formal care | 2 observations; excluding them changes family care from −5.03 to −5.04 and leaves formal care at +8.8 |
| Days above 31 or hours above 24 | Capped at 31 and 24 | 0 |
| Age missing | Observation dropped | 0 |
| Household income missing or negative | Set to the sample median, with a missing-income indicator in every regression | 39 |
| Weight missing or zero | Dropped from the weighted check only | 178 |
| LTCI-use question not asked (non-applicants) | Coded as not using LTCI | 3,975 (a structural skip, not item non-response; see Section 4) |

## 4. Sample selection

| Step | Observations |
|---|---|
| All respondents, waves 5–9 | 34,924 |
| All 17 need items answered and help needed with at least one | 4,410 |
| Report a helper, or that no one helped | 4,410 |
| Days and hours reported for every family or formal helper | 4,404 |
| Age known: **analysis sample** | **4,404** (2,286 people; 343 LTCI-user observations) |

**Who is asked about LTCI use.** KLoSA asks in three steps: awareness (`C318n`), application (`C319n`), then current use (`C320n`, asked only of applicants). The 3,975 blanks are people the survey correctly did not ask:

| Group | Observations | Family h/week | Formal h/week | Need score |
|---|---|---|---|---|
| Using LTCI | 343 | 14.1 | 16.5 | 17.1 |
| Applied, not using | 86 | 8.9 | 3.3 | 10.9 |
| Aware, never applied | 1,897 | 11.1 | 2.0 | 7.1 |
| Not aware of LTCI | 2,078 | 12.8 | 3.9 | 10.1 |

The main comparison is therefore between users and a group that is 90% non-applicants.

**Applicants-only comparison** (Table D1, columns 8–9: users against applicants not using LTCI, 429 observations): family care **+1.3 hours (95% CI −4.7 to +7.4)**, formal care **+10.4 hours (95% CI +3.2 to +17.5)**. This is close to the within-person result (+1.1 and +6.9). Selection into applying may therefore explain the negative pooled association of −5.0, but neither comparison is causal, and applicants who are not using LTCI may themselves be a selected group (refused a grade, or choosing not to use it).

## 5. Corrections made to `check_e.py`

**(a) Dementia-diagnosis control.** The original script counted codes 1 and 3 of `chronic_m` as a dementia diagnosis. The labels of the raw item `Cadd_01` show that code 3 is "mild cognitive impairment": 81 of the 82 code-3 observations answer code 3 on `Cadd_01`, and the remaining one was not asked in that wave. Code 3 is therefore neither a dementia diagnosis nor a confirmed negative. Four treatments of it:

| Treatment of code 3 | LTCI coefficient | 95% CI | n |
|---|---|---|---|
| Counted as dementia (original script) | −5.72 | −10.5 to −1.0 | 2,524 |
| Counted as no diagnosis | −5.34 | −10.2 to −0.4 | 2,524 |
| Excluded | −7.14 | −11.5 to −2.8 | 2,442 |
| **Separate controls for dementia and for mild cognitive impairment (now used)** | **−5.71** | **−10.4 to −1.0** | 2,524 |
| For reference: no diagnosis control | −5.11 | −10.1 to −0.1 | 2,524 |

The corrected script uses separate controls, which keeps every observation and uses the documented meaning of each code. The reported value stays −5.7; the interval changes slightly. The paper's Table D1, column (4), and the Appendix D text now report this specification and the range across treatments.

**(b) Need-score summation.** The three need sub-scores are now summed with `min_count=3`, so an observation with any unanswered item is excluded at the first selection step rather than later. This moves one observation from the final step (previously mislabelled "age known") to the first, changes the intermediate counts from 4,411 and 4,405 to 4,410 and 4,404, and leaves the analysis sample and all estimates unchanged. The flow label "all 17 items answered" is now accurate at the step where it appears.

## 6. Other checks

Counting voluntary workers and "others" as formal care changes the formal-care estimate from +8.8 to +8.3 and leaves family care at −5.0.

## 7. Files

- `check_e.py`: the analysis script, with the corrections and the applicants-only comparison.
- `check_e_audit.py`: `check_e.py` unchanged, followed by an audit section that produces Sections 3–6 and writes `output/audit.txt`. Like the main outputs, `audit.txt` is created in exclusive mode, so an existing file is never overwritten; run it with a new, empty output folder.
- `output/audit.txt`: the audit output from this run.
- Software: Python 3.13 with the exact versions in `requirements-check-e.txt` (numpy 2.5.3, pandas 3.0.5, statsmodels 0.15.0, pyreadstat 1.3.8).
