# Config Text Replacer — Automation Tester

**[Test Design →](https://github.com/Anna-Yan/ConfigTextReplacerTest/blob/main/TEST_DESIGN.md)**

Reads key=value pairs from a configuration file and replaces each key by its value for **all non-overlapping matches** in a text file. Changed lines are **sorted by total number of symbols replaced** (most changed first); unchanged lines follow. Result is printed to the console.

## Requirements (implemented)

- **Input:** Config file (key=value per line) and text file paths as **command line arguments**.
- **Replace:** For each line, replace every key by its value; matches are **non-overlapping** (longer keys preferred at each position).
- **Sort:** Output all lines so that **changed** lines appear first, ordered by **total symbols replaced** (descending); **unchanged** lines last (original order).
- **Output:** Full resulting text to **console**.
- Config values are unique; no need to prevent re-replacement of already changed text.

## Usage

```bash
python3 config_text_replacer.py <config_file> <text_file>
```

**Example (with provided samples):**

```bash
python3 config_text_replacer.py sample_config.txt sample_text.txt
```

**Expected output for sample files:**

```
b#sjcf_znsyybvo!
dzjf#zemfzocfnz%
jgreyk6hnze
cnhjrfyjvth3nxr
```

## Sample files

- **sample_config.txt** / **sample_text.txt** — Small sample (4 lines, 3 keys) from the task description.
- **sample_config_big.txt** / **sample_text_big.txt** — Big sample (400 lines, 50 keys) for regression test REGR-007.

## Running tests

All tests use **unittest**. **73 tests** in total. Key tests run for both **normal (small)** and **big** sample files where applicable.

### 1. Run all tests (no coverage)

```bash
python3 -m unittest discover -s tests -p "test_*.py" -v
```

### 2. Run with 100% coverage and best terminal report

Install coverage once (use a venv if you prefer):

```bash
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Then run tests with coverage and show the report in the terminal:

```bash
# Run tests and collect coverage
coverage run -m unittest discover -s tests -p "test_*.py" -v

# Best terminal report: missing lines + percentage
coverage report -m
```

**How to see coverage in the terminal (quick reference):**

```bash
# 1) Install coverage once (from project root)
pip install -r requirements.txt

# 2) Run tests with coverage
coverage run -m unittest discover -s tests -p "test_*.py" -v

# 3) Show report in terminal (with missing line numbers)
coverage report -m
```

One-liner: `coverage run -m unittest discover -s tests -p "test_*.py" && coverage report -m`

Example terminal output:

```
Name                      Stmts   Miss  Cover   Missing
-----------------------------------------------------
config_text_replacer.py      45      0   100%
-----------------------------------------------------
TOTAL                        45      0   100%
```

The **Missing** column lists line numbers not covered (if any).

**Other useful report commands:**

| Command | What you get |
|--------|----------------|
| `coverage report -m` | Terminal table with **%** and **missing line numbers** |
| `coverage report -m --skip-empty` | Same, hide files with no statements |
| `coverage html` then open `htmlcov/index.html` | Full HTML report (click-through to source) |
| `coverage report --fail-under=100` | Exit with error if coverage &lt; 100% (CI) |

### 3. One-command script (tests + report)

```bash
chmod +x run_tests.sh
./run_tests.sh
```

If `coverage` is installed, this runs tests with coverage and then `coverage report -m`. Otherwise it only runs the tests.

### 4. Run by test type

| Type | Command |
|------|---------|
| **Unit** (black/white-box) | `python3 -m unittest tests.test_config_text_replacer_istqb -v` |
| **Regression** | `python3 -m unittest tests.test_regression -v` |
| **Integration** | `python3 -m unittest tests.test_integration -v` |
| **Functional** | `python3 -m unittest tests.test_functional -v` |
| **E2E** | `python3 -m unittest tests.test_e2e -v` |
| **Performance** | `python3 -m unittest tests.test_performance -v` |

See **TEST_DESIGN.md** for test techniques and the full list of test cases.

## CI — GitHub Actions (YAML)

The project includes a **YAML workflow** so tests run automatically on GitHub:

- **File:** `.github/workflows/tests.yml`
- **When:** On every push and pull request to `main` or `master`
- **What it does:** Sets up Python, installs dependencies from `requirements.txt`, runs all 73 tests, then runs coverage and prints the report

If you push this repo to GitHub, the **Actions** tab will show the test runs. No YAML file was required for local development; it is only for automated testing in the cloud.

## Project layout

- `config_text_replacer.py` — main script and core logic
- `sample_config.txt` / `sample_text.txt` — small sample
- `sample_config_big.txt` / `sample_text_big.txt` — big sample (400 lines, 50 keys)
- `tests/test_config_text_replacer_istqb.py` — unit tests (black-box, white-box)
- `tests/test_regression.py` — regression tests (golden outputs)
- `tests/test_integration.py` — integration tests (components + file I/O)
- `tests/test_functional.py` — functional/requirements tests
- `tests/test_e2e.py` — end-to-end tests (CLI subprocess)
- `tests/test_performance.py` — performance tests (time limits)
- `TEST_DESIGN.md` — test design and technique mapping
- `.github/workflows/tests.yml` — GitHub Actions workflow (run tests on push/PR)
