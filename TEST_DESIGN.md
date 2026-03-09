# Test Design Document — Config Text Replacer

**Purpose:** This document describes how the tests for the Config Text Replacer are designed. It uses standard test types and techniques (black-box, white-box) so that anyone can understand what is tested and why.

**Total tests:** 73 (unit, regression, integration, functional, end-to-end, performance). Many tests run for both **normal (small)** and **big** sample files.

---

## At a glance

| Test type        | File                          | What it checks                                      |
|------------------|-------------------------------|-----------------------------------------------------|
| **Unit**         | test_config_text_replacer_istqb.py | Single functions, boundaries, rules (black/white-box) |
| **Regression**   | test_regression.py            | Fixed scenarios — if output changes, something broke |
| **Integration** | test_integration.py           | Config + replace + files working together           |
| **Functional**   | test_functional.py            | Requirements (REQ-01 to REQ-06) and user scenarios  |
| **End-to-end**   | test_e2e.py                   | Full app run from command line (real process)       |
| **Performance**  | test_performance.py           | Large files finish in time (e.g. &lt; 2 s for 10k lines) |

---

## 1. Test types (in simple words)

- **Unit** — Test one function at a time (e.g. load config, replace in a line).
- **Functional** — Test that the app does what the requirements say (replace keys, sort lines, output text).
- **Integration** — Test that loading config, replacing text, and reading/writing files work together.
- **Regression** — Test fixed inputs and expected outputs; if the output changes, we have a regression.
- **End-to-end (E2E)** — Run the real script with real arguments and check exit code and output.
- **Performance** — Check that big inputs (many lines, many keys) finish in a few seconds.
- **White-box** — Test specific branches in the code (e.g. “no matches” vs “has matches”).

---

## 2. Black-box testing (without looking at code)

We group inputs and test typical and edge cases.

### Equivalence partitioning (EP)

We split inputs into groups and pick one example from each:

- Valid config: one pair, many pairs, with spaces, empty lines.
- Invalid: missing file, empty config file.
- Text line: empty, no match, one match, many matches.

### Boundary value analysis (BVA)

We test at the edges:

- Empty line, single character, one match vs many matches.
- Longest key wins when keys overlap (e.g. `bb` before `b`).

### Decision table / rules

We test combinations of conditions:

- Non-overlapping: e.g. `bbbb` → two separate `bb` replacements.
- Case-sensitive: `C` and `c` are different.
- Special characters in keys (e.g. `.`) are escaped and work.

---

## 3. White-box testing (using code structure)

We make sure important branches are executed:

- `replace_line`: no matches → line unchanged; with matches → new line and correct count.
- `process_file`: file missing, config empty, mix of changed/unchanged lines, sort order.

---

## 4. Positive vs negative tests

- **Positive:** Valid config and text, correct output, correct sort order, CLI with 2 arguments.
- **Negative:** Config file not found, text file not found, wrong number of arguments, empty config, malformed line (e.g. `=value` with no key).

---

## 5. Unit test cases (test_config_text_replacer_istqb.py) — 39 tests

| # | Group | What is tested |
|---|--------|----------------|
| 1–6  | Load config   | Single pair, multiple pairs, spaces, empty lines, file not found, empty file |
| 7–13 | Replace line  | Empty line, no match, one match, many matches, longest key first, boundaries |
| 14–17| Non-overlapping & case | `bbbb` → two matches, `C` vs `c`, longest key first, special chars |
| 18–20| replace_line branches | No matches, with matches, multiple keys |
| 21–24| process_file   | File not found, empty config, sort order, all unchanged |
| 25–27| Requirements  | Sample output, no double replace, special chars in key |
| 28–33| Errors & main  | Empty key skipped, wrong args, file not found, empty config, success path, `__main__` |
| 34–39| Extra         | Value with `=`, empty value, Unicode, single line, tie in count |

---

## 6. Regression tests — 6 tests

Fixed inputs and expected outputs. If the result changes, it’s a regression.

| ID        | Scenario                    |
|-----------|-----------------------------|
| REGR-001  | Sample config + sample text (official task) |
| REGR-002  | One key, one line           |
| REGR-003  | `bbbb` → non-overlapping `bb` |
| REGR-004  | Sort by “symbols replaced” (desc) |
| REGR-005  | Config parsing (spaces, empty lines) |
| REGR-006  | Case-sensitive replacements |
| REGR-007  | **Big sample:** 400 lines, 50 keys (`sample_config_big.txt` + `sample_text_big.txt`). Same line count, sort order, known replacements. |

---

## 7. Integration tests — 7 tests

- Config load → replace in line (pipeline).
- process_file for **both small and big sample** (line count, non-empty output).
- Multiple keys, non-overlapping.
- process_file reads real files from disk.
- Unchanged lines stay at the end.
- Empty line in text.
- Matches applied in the right order.

---

## 8. Functional tests — 9 tests

| Requirement | What we check |
|-------------|----------------|
| REQ-01 | Read key=value from config file |
| REQ-02 | Replace key by value in text |
| REQ-03 | Only non-overlapping matches |
| REQ-04 | Sort changed lines by symbols replaced (desc) |
| REQ-05 | Unchanged lines after changed lines |
| REQ-06 | Output is full resulting text |
| + 3 user scenarios (sample files, one replacement per line, no matches) |

---

## 9. End-to-end tests — 7 tests

- Run script with **small** sample files → exit 0, correct output.
- Run script with **big** sample files → exit 0, 400 lines, unchanged line present.
- Run with temp files → exit 0.
- No matches → output unchanged.
- Wrong number of arguments → exit 2, usage message.
- Config not found → exit 1.
- Text file not found → exit 1.

---

## 10. Performance tests — 4 tests

- 100 lines, 10 keys — &lt; 0.5 s.
- 1000 lines, 1 key — &lt; 0.5 s.
- 10k lines, 50 keys — &lt; 2 s.
- 50k lines, 100 keys — &lt; 5 s.

---

## 11. How to run the tests

**Run all 73 tests:**

```bash
python3 -m unittest discover -s tests -p "test_*.py" -v
```

**Run by type:**

```bash
python3 -m unittest tests.test_config_text_replacer_istqb -v   # Unit
python3 -m unittest tests.test_regression -v                   # Regression
python3 -m unittest tests.test_integration -v                  # Integration
python3 -m unittest tests.test_functional -v                    # Functional
python3 -m unittest tests.test_e2e -v                          # E2E
python3 -m unittest tests.test_performance -v                   # Performance
```

**With coverage report in terminal:**

```bash
coverage run -m unittest discover -s tests -p "test_*.py" -v
coverage report -m
```

---

*This test design was created for the Config Text Replacer project using standard test types and techniques (black-box, white-box, functional, etc.).*
