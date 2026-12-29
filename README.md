# Aga Melendres Reubal: QA Testing Portfolio

Entry-level QA / software tester. This repository holds my portfolio website and practice test automation for three public demo websites.

## What's inside

| File | Description |
|---|---|
| `index.html` | Portfolio website |
| `test_saucedemo.py` | 13 tests for [Sauce Demo](https://www.saucedemo.com) (online store) |
| `test_automation_exercise.py` | 13 tests for [Automation Exercise](https://automationexercise.com) (shopping website) |
| `test_orangehrm.py` | 13 tests for [OrangeHRM demo](https://opensource-demo.orangehrmlive.com) (HR system) |
| `conftest.py` | Saves a screenshot of every test case |

## Tools used

Python, pytest, Playwright (Chromium)

## How to run the tests

### 1. Install Python

Download it from [python.org](https://www.python.org/downloads/). On Windows, tick **Add python.exe to PATH**.

### 2. Download this repository

Click **Code**, then **Download ZIP**, and extract it. Open Command Prompt or a terminal in the extracted folder.

### 3. Install the requirements

```
python -m pip install pytest-playwright
python -m playwright install chromium
```

### 4. Run the tests

First go to the folder that holds the test files. Command Prompt does not find them from anywhere else.

```
cd path\to\the\folder
```

For example, `cd %USERPROFILE%\Desktop\automation`. Then run:

```
python -m pytest test_saucedemo.py -v
python -m pytest test_automation_exercise.py -v
python -m pytest test_orangehrm.py -v
```

To watch the browser while the tests run, add `--headed --slowmo 500`.

To run only selected tests, use `-k`:

```
python -m pytest test_saucedemo.py -v -k "tc01 or tc02"
```

Every test saves a screenshot in the `screenshots` folder, named with the test case and PASS or FAIL.

## Latest results (December 28, 2026, Windows)

| Project | Passed | Failed | To retest |
|---|---|---|---|
| Sauce Demo | 9 | 4 | 0 |
| Automation Exercise | 13 | 0 | 0 |
| OrangeHRM | 11 | 0 | 2 |

## Problems found on Sauce Demo

These are on test accounts that the practice site provides for finding bugs.

| ID | Account | Expected | Actual |
|---|---|---|---|
| TC-06 | `problem_user` | Each product has its own picture | All six show the same 404 picture |
| TC-07 | `performance_glitch_user` | Product list opens within 3 seconds (my target) | Took 5.2 to 5.6 seconds |
| TC-08 | `error_user` | Products sort from low to high price | Order did not change correctly |
| TC-09 | `visual_user` | Same prices as `standard_user` | Prices were different |

## Notes

- **Tests to retest:** OrangeHRM TC-06 and TC-08. The connection timed out in the latest run. Both passed in earlier runs.
- These are public demo sites, so speed and data can change between runs.
- Use made-up data only.
- The test scripts were drafted with AI assistance. I ran them and recorded the results.

## Contact

reubal.aga0607@gmail.com
