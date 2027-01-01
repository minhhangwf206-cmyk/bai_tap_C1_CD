from selenium.common.exceptions import WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait


def tid(name):
    """Tìm phần tử theo thuộc tính data-testid."""
    return By.CSS_SELECTOR, f"[data-testid='{name}']"


class CertificatePage:
    """Page Object của trang /certificates."""

    def __init__(self, driver, base_url):
        self.driver = driver
        self.url = base_url + "/certificates"

    def open(self):
        self.driver.get(self.url)
        return self

    def find(self, name):
        return self.driver.find_element(*tid(name))

    def click(self, name):
        """Cuộn phần tử vào giữa màn hình rồi mới bấm."""
        element = self.find(name)
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center', behavior: 'instant'})", element)
        element.click()

    def _click_and_wait_reload(self, name):
        """Bấm nút rồi chờ trang mới tải xong."""
        self.driver.execute_script("window.trangCu = true")
        self.click(name)
        WebDriverWait(self.driver, 15, ignored_exceptions=[WebDriverException]).until(
            lambda d: d.execute_script("return !window.trangCu && document.readyState === 'complete'"))

    # ----- Form đăng ký -----
    def fill(self, type="enrollment", purpose="personal_file", other=None,
             quantity="1", email="sv005@stl.test", delivery="office", confirm=True):
        """Mặc định điền dữ liệu hợp lệ; truyền tham số để đổi 1 trường."""
        Select(self.find("certificate-type")).select_by_value(type)
        Select(self.find("purpose")).select_by_value(purpose)
        if other is not None:
            self.find("other-purpose").send_keys(other)
        for name, value in (("quantity", quantity), ("contact-email", email)):
            box = self.find(name)
            box.clear()
            box.send_keys(value)
        if delivery:
            self.click(f"delivery-{delivery}")
        if confirm != self.find("confirm-information").is_selected():
            self.click("confirm-information")
        return self

    def submit(self):
        self._click_and_wait_reload("submit-request")
        return self

    def reset(self):
        self.click("reset-form")
        return self

    def set_option_value(self, name, option_value, new_value):
        """Giả lập người dùng sửa giá trị trong HTML (F12) trước khi gửi."""
        self.driver.execute_script(
            "const e = arguments[0]; const o = e.options ? "
            "[...e.options].find(x => x.value === arguments[1]) : e; o.value = arguments[2];",
            self.find(name), option_value, new_value)
        return self

    def values(self):
        """Giá trị hiện tại của mọi trường trong form."""
        return {
            "type": self.find("certificate-type").get_property("value"),
            "purpose": self.find("purpose").get_property("value"),
            "other": self.find("other-purpose").get_property("value"),
            "quantity": self.find("quantity").get_property("value"),
            "email": self.find("contact-email").get_property("value"),
            "office": self.find("delivery-office").is_selected(),
            "by_email": self.find("delivery-email").is_selected(),
            "confirm": self.find("confirm-information").is_selected(),
        }

    # ----- Thông báo -----
    def _code(self, name):
        found = self.driver.find_elements(*tid(name))
        return found[0].get_attribute("data-code") if found else None

    def field_error(self, field):
        return self._code(f"{field}-error")

    def success_code(self):
        return self._code("success-message")

    def error_code(self):
        return self._code("error-message")

    # ----- Lịch sử và hủy -----
    def history(self):
        """Danh sách yêu cầu, từ trên xuống dưới."""
        return self.driver.execute_script("""
            const text = (row, name) => row.querySelector(`[data-testid="${name}"]`).textContent.trim();
            return [...document.querySelectorAll('[data-testid="request-row"]')].map(row => ({
                id: row.dataset.requestId,
                code: row.dataset.requestCode,
                status: row.dataset.status,
                status_text: text(row, 'request-status'),
                type_text: text(row, 'request-certificate-type'),
                quantity: text(row, 'request-quantity'),
                purpose: text(row, 'request-purpose'),
                can_cancel: !!row.querySelector('[data-testid="cancel-request-button"]'),
            }));
        """)

    def click_cancel(self):
        """Bấm Hủy yêu cầu ở đơn đang chờ đầu tiên."""
        self.click("cancel-request-button")
        WebDriverWait(self.driver, 5).until(EC.visibility_of_element_located(tid("cancel-confirmation-modal")))
        return self

    def dismiss(self):
        self.click("dismiss-cancel-button")
        WebDriverWait(self.driver, 5).until(EC.invisibility_of_element_located(tid("cancel-confirmation-modal")))
        return self

    def confirm_cancel(self):
        self._click_and_wait_reload("confirm-cancel-button")
        return self

    def force_cancel(self, request_id):
        """Giả lập người dùng sửa đường dẫn để hủy đơn có id bất kỳ."""
        self.driver.execute_script(
            "document.getElementById('cancel-certificate-form').action = arguments[0];"
            "document.getElementById('cancel-confirmation-modal').showModal();",
            f"{self.url}/{request_id}")
        return self.confirm_cancel()

    def headers(self):
        return [th.text.strip() for th in self.find("request-history-table").find_elements(By.TAG_NAME, "th")]

    def cancel_all_pending(self):
        while self.driver.find_elements(*tid("cancel-request-button")):
            self.click_cancel().confirm_cancel()
        return self
