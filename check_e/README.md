# Check E: KLoSA household survey analysis

`check_e.py` computes Check E (Section 5.6 and Appendix D of the paper): among older Koreans who need help with daily activities, how weekly family and formal care hours differ between people using long-term care insurance (LTCI) and people who are not. The results are associations, not causal effects.

## Data (not included)

Register with the Korea Employment Information Service and download the KLoSA public-use respondent files (Stata format) for waves 5–9:

`str05_e.dta`, `str06_e.dta`, `str07_e.dta`, `str08_e.dta`, `str09_e.dta`

Put them in one folder. Do not add them to this repository.

## Run

```bash
pip install -r requirements-check-e.txt
python check_e/check_e.py <folder with the .dta files> <new empty output folder>
```

It takes under a minute and refuses to overwrite an existing results file. Compare the new folder with `check_e/output/`; on the author's machine every file is identical.

## Definitions

- **Need score (0–34):** 17 activities (8 ADL, 6 IADL and 3 cognitive: managing money, using the phone, taking medication), each scored 0 (no help), 1 (some help) or 2 (help in every respect). Observations with any item unanswered are dropped.
- **Family care hours a week:** helpers coded 2–50 (spouse, parents and parents-in-law, children, siblings, in-laws, grandchildren, other relatives); days a month × hours a day ÷ (52/12), summed over up to five helpers.
- **Formal care hours a week:** helpers coded 53 (publicly provided) and 54 (personally hired).
- **LTCI use:** `C320n` = 1 ("currently using it"). This question is asked only of people who applied for LTCI, so the comparison group also includes people who never applied.
- **Missing values:** an observation is dropped if a family or formal helper has missing days or hours (6 cases) or age is missing (1 case). Missing household income (39 cases) is set to the median, with an indicator.

Analysis sample: 4,404 observations of 2,286 people, 343 of them observations of LTCI users.
