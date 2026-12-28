"""Saves a screenshot of every test case into the screenshots folder.

Put this file in the same folder as the test scripts. pytest loads it by itself.
"""
from pathlib import Path

import pytest

FOLDER = Path(__file__).parent / "screenshots"


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    # Take the picture right after the test steps, while the browser is still open.
    # A test that fails during setup (for example the site does not load) is captured too.
    if not (report.when == "call" or (report.when == "setup" and report.failed)):
        return
    page = item.funcargs.get("page")
    if page is None:
        return

    site = item.path.stem.replace("test_", "")
    result = "PASS" if report.passed else "FAIL" if report.failed else "SKIP"
    folder = FOLDER / site
    folder.mkdir(parents=True, exist_ok=True)

    # Remove the older picture of this test so only the latest result remains.
    for old in folder.glob(f"{item.originalname}__*.png"):
        old.unlink()

    try:
        page.screenshot(path=folder / f"{item.originalname}__{result}.png", full_page=True, timeout=15000)
    except Exception as error:
        print(f"Could not take a screenshot for {item.originalname}: {error}")
