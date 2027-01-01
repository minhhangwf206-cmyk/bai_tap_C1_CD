import csv
import os
import subprocess
from pathlib import Path

import pytest
from selenium import webdriver

from pages.certificate_page import CertificatePage
from pages.login_page import LoginPage

BASE_URL = os.getenv("BASE_URL", "http://127.0.0.1:8000")
PROJECT = Path(__file__).resolve().parents[2]            # thư mục có file artisan
ARTIFACTS = PROJECT / "selenium" / "artifacts" / "giay_xac_nhan"
RESULTS = []


@pytest.fixture(scope="session", autouse=True)
def seed_data():
    """Nạp 4 đơn mẫu CERT-TEST-001..004 trước khi chạy."""
    subprocess.run(["php", "artisan", "db:seed", "--class=CertificateRequestTestSeeder", "--force"],
                   cwd=PROJECT, check=True)


@pytest.fixture(scope="session")
def driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--window-size=1400,1000")
    if os.getenv("HEADLESS"):
        options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
    browser = webdriver.Chrome(options=options)
    yield browser
    browser.quit()


@pytest.fixture
def login_as(driver):
    """Đăng nhập tài khoản bất kỳ rồi mở trang giấy xác nhận."""
    def _login(username):
        LoginPage(driver, BASE_URL).login(username)
        return CertificatePage(driver, BASE_URL).open()
    return _login


@pytest.fixture
def page(login_as):
    """Trang của sv005, đã hủy hết đơn đang chờ để test không ảnh hưởng nhau."""
    return login_as("sv005").cancel_all_pending().open()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Chụp màn hình và ghi kết quả từng test case."""
    report = (yield).get_result()
    if report.when == "call" or (report.when == "setup" and report.failed):
        ARTIFACTS.mkdir(parents=True, exist_ok=True)
        tc = item.callspec.id if hasattr(item, "callspec") else item.name.split("_")[1].upper()
        RESULTS.append((tc, "PASS" if report.passed else "FAIL"))
        if "driver" in item.funcargs:
            item.funcargs["driver"].save_screenshot(str(ARTIFACTS / f"{tc}_{RESULTS[-1][1]}.png"))


def pytest_sessionfinish():
    if RESULTS:
        with open(ARTIFACTS / "ket_qua.csv", "w", newline="", encoding="utf-8-sig") as f:
            csv.writer(f).writerows([("Mã TC", "Kết quả"), *sorted(RESULTS)])
