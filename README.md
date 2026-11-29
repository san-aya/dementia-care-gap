# The Dementia Care Gap: replication code

Code, outputs and sources for **"Eligibility Thresholds, Present Bias, and the Hidden Cost of Dementia Care: A Model of Korea's 2018 Reform and Singapore's 2025 Decision"** by Sanaya Bansal.

The paper builds a calibrated household model of how long-term care insurance rules (eligibility, benefit caps, price subsidies and cash payouts) shape the split of dementia care between families and paid providers in South Korea and Singapore. This repository lets anyone re-run every number, table and figure.

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/san-aya/dementia-care-gap/blob/main/notebook/dementia_care_model.ipynb)
![Reproduce model results](https://github.com/san-aya/dementia-care-gap/actions/workflows/reproduce.yml/badge.svg)

## What is here

| Folder | Contents | Needs data? |
| --- | --- | --- |
| `notebook/` | `dementia_care_model.ipynb`: the model, calibration, numerical checks of the propositions, sensitivity analysis, Checks A–D and the day-care scenarios, saved with its outputs | No: every parameter is typed into the notebook |
| `outputs/` | Everything the notebook prints (`printed_results.txt`), the sensitivity table and all figures as they appear in the paper | – |
| `check_e/` | `check_e.py`: the household survey analysis (Check E, Appendix D) and its saved output; `VERIFICATION.md` and `check_e_audit.py`: the verification of variable definitions, missing values and sample selection | Yes: KLoSA files, not included |
| `source_log/` | `source_log.xlsx`: every observed value in the paper with its primary source and link | – |
| `tools/` | `check_outputs.py`: re-runs the notebook and confirms that its printed results and the sensitivity table match the saved outputs | No |

The first cell of the notebook maps every table, figure and proposition in the paper to the section that produces it.

## Reproduce the model results

**In the browser:** click *Open in Colab* above, then *Runtime → Run all*. It takes two to three minutes.

**On your computer** (Python 3.13; `requirements.txt` pins the exact package versions used for the paper):

```bash
pip install -r requirements.txt nbconvert==7.17.2 ipykernel==7.4.0
python tools/check_outputs.py
```

This re-runs the notebook in a temporary folder and checks that its printed results and sensitivity table match the saved versions. Every push to this repository runs the same check automatically (badge above).

## Reproduce Check E (household survey analysis)

Check E uses the Korean Longitudinal Study of Aging (KLoSA), waves 5–9 (2014–2022). The survey files are distributed by the Korea Employment Information Service after free registration ([English page](https://survey.keis.or.kr/eng/klosa/databoard/List.jsp); [Korean download page](https://survey.keis.or.kr/klosa/klosadownload/List.jsp)) and may not be redistributed, so they are **not** included here. See [`check_e/README.md`](check_e/README.md).

## What the checks show, and what they do not

The checks confirm that the code reproduces the stated model and the reported numbers. They do not show that the model's behavioural assumptions describe real households. All checks so far were run by the author; an independent replication by someone else has not yet been done.

## Licence and citation

Code: MIT licence (see `LICENSE`). To cite, see `CITATION.cff`.
