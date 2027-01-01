from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class LoginPage:
    """Page Object của trang /login."""

    def __init__(self, driver, base_url):
        self.driver = driver
        self.base_url = base_url

    def login(self, username, password="Lab@12345"):
        # Xóa cookie để chắc chắn đã thoát tài khoản trước đó.
        self.driver.get(self.base_url + "/login")
        self.driver.delete_all_cookies()
        self.driver.get(self.base_url + "/login")
        self.driver.find_element(By.CSS_SELECTOR, "[data-testid=login-username]").send_keys(username)
        self.driver.find_element(By.CSS_SELECTOR, "[data-testid=login-password]").send_keys(password)
        self.driver.find_element(By.CSS_SELECTOR, "[data-testid=login-submit]").click()
        WebDriverWait(self.driver, 10).until(EC.url_contains("/dashboard"))
