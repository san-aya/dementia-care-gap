# Check E: KLoSA household survey analysis

`check_e.py` computes Check E (Section 5.6 and Appendix D of the paper): among older Koreans who need help with daily activities, how weekly family and formal care hours differ between people using long-term care insurance (LTCI) and people who are not. The results are associations, not causal effects.

## Data (not included)

The Korean Longitudinal Study of Aging (KLoSA) is distributed free by the Korea Employment Information Service after registration:

- English information page: <https://survey.keis.or.kr/eng/klosa/databoard/List.jsp>
- Data download (Korean): <https://survey.keis.or.kr/klosa/klosadownload/List.jsp>

Download the public-use respondent files in Stata format for waves 5–9:

`str05_e.dta`, `str06_e.dta`, `str07_e.dta`, `str08_e.dta`, `str09_e.dta`

Put them in one folder. Do not add them to this repository: KLoSA's terms do not allow redistribution.

## Run

Python 3.13, with the exact versions used for the paper:

```bash
pip install -r requirements-check-e.txt
python check_e/check_e.py <folder with the .dta files> <new empty output folder>
```

It takes under a minute and never overwrites an existing results file. Compare the new folder with `check_e/output/`; on the author's machine every file is identical.

## Files

| File | What it is |
|---|---|
| `check_e.py` | The analysis. Writes the six files in `output/` except `audit.txt`. |
| `check_e_audit.py` | `check_e.py` unchanged, followed by an audit section that checks coding choices and writes `audit.txt` as well. |
| `VERIFICATION.md` | Variable definitions, missing-value handling, sample selection and the audit findings. |
| `output/check_e_results.txt` | Everything `check_e.py` prints, including the sample flow. |
| `output/check_e_table.csv` | Table D1 of the paper (columns 1–9; column 5b, clustered by enumeration district, is printed in `check_e_results.txt`). |
| `output/check_e_means.csv`, `check_e_event_time.csv`, `check_e_balanced_pre.csv`, `check_e_balanced_post.csv` | Means by need and LTCI use, and the event-time and balanced panels behind Table D2. |
| `output/audit.txt` | The audit output. |

## Key definitions (full list in `VERIFICATION.md`)

- **Need score (0–34):** 17 activities (8 ADL, 6 IADL, 3 cognitive), each scored 0, 1 or 2. Observations with any item unanswered are dropped.
- **Family care hours a week:** helpers coded 2–50 (relatives); days a month × hours a day ÷ (52/12), summed over up to five helpers.
- **Formal care hours a week:** helpers coded 53 (publicly provided) and 54 (personally hired).
- **LTCI use:** `C320n` = 1. The question is asked only of people who applied for LTCI, so in columns 1–5 the comparison group is mostly people who never applied. Columns 8–9 compare users only with applicants who are not using LTCI.
- **Diagnosis controls (column 4, waves 7–9):** separate indicators for dementia (`chronic_m` = 1) and mild cognitive impairment (`chronic_m` = 3).

Analysis sample: 4,404 observations of 2,286 people, 343 of them observations of LTCI users.
