"""Re-run the notebook from a clean start and confirm it reproduces the saved outputs.

Usage (from the repository folder):
    python tools/check_outputs.py

The notebook is copied to a temporary folder and executed there, so nothing in the repository is changed.
It then compares (1) everything the notebook prints with outputs/printed_results.txt and
(2) the sensitivity table it writes with outputs/sensitivity_table.csv.
"""
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
NOTEBOOK = ROOT / "notebook" / "dementia_care_model.ipynb"
SAVED_PRINTED = ROOT / "outputs" / "printed_results.txt"
SAVED_TABLE = ROOT / "outputs" / "sensitivity_table.csv"


def printed_output(nb_path):
    nb = json.loads(nb_path.read_text(encoding="utf-8"))
    errors = [o for c in nb["cells"] for o in c.get("outputs", []) if o.get("output_type") == "error"]
    if errors:
        sys.exit(f"FAIL: the notebook raised an error: {errors[0].get('ename')}: {errors[0].get('evalue')}")
    return "".join("".join(o.get("text", "")) for c in nb["cells"] for o in c.get("outputs", [])
                   if o.get("output_type") == "stream" and o.get("name") == "stdout")


def main():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        shutil.copy(NOTEBOOK, tmp / NOTEBOOK.name)
        subprocess.run([sys.executable, "-m", "jupyter", "nbconvert", "--to", "notebook", "--execute",
                        NOTEBOOK.name, "--output", "executed.ipynb",
                        "--ExecutePreprocessor.timeout=1800"], cwd=tmp, check=True)
        new_printed = printed_output(tmp / "executed.ipynb")
        new_table = (tmp / "sensitivity_table.csv").read_text(encoding="utf-8")

    ok = True
    saved_printed = SAVED_PRINTED.read_text(encoding="utf-8")
    if new_printed == saved_printed:
        print(f"OK: printed output matches ({len(saved_printed.splitlines())} lines)")
    else:
        ok = False
        old, new = saved_printed.splitlines(), new_printed.splitlines()
        first = next((i for i, (a, b) in enumerate(zip(old, new)) if a != b), min(len(old), len(new)))
        print(f"FAIL: printed output differs from line {first + 1}")
        print("  saved:", old[first] if first < len(old) else "<end>")
        print("  new:  ", new[first] if first < len(new) else "<end>")

    saved_table = SAVED_TABLE.read_text(encoding="utf-8")
    if new_table == saved_table:
        print(f"OK: sensitivity table matches ({len(saved_table.splitlines()) - 1} rows)")
    else:
        ok = False
        print("FAIL: sensitivity_table.csv differs")

    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
