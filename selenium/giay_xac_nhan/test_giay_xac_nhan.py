"""Bài 2 - Chức năng Giấy xác nhận (TV5 - Khánh Ngọc). Mã TC khớp bảng test case."""
import pytest

NOI_DUNG_10 = "Xin học bổ"      # đúng 10 ký tự, có dấu tiếng Việt


# Mỗi dòng: dữ liệu sai của 1 trường, trường báo lỗi, mã lỗi mong đợi
@pytest.mark.parametrize("data, field, code", [
    pytest.param({"type": ""}, "certificate-type", "CERT_TYPE_REQUIRED", id="TC01"),
    pytest.param({"purpose": ""}, "purpose", "CERT_PURPOSE_REQUIRED", id="TC02"),
    pytest.param({"purpose": "other", "other": ""}, "other-purpose", "CERT_OTHER_PURPOSE_REQUIRED", id="TC03"),
    pytest.param({"purpose": "other", "other": "a" * 9}, "other-purpose", "CERT_OTHER_PURPOSE_LENGTH", id="TC04"),
    pytest.param({"purpose": "other", "other": "a" * 501}, "other-purpose", "CERT_OTHER_PURPOSE_LENGTH", id="TC05"),
    pytest.param({"purpose": "other", "other": "   " + "a" * 9 + "   "}, "other-purpose", "CERT_OTHER_PURPOSE_LENGTH", id="TC06"),
    pytest.param({"quantity": ""}, "quantity", "CERT_QUANTITY_REQUIRED", id="TC07"),
    pytest.param({"quantity": "0"}, "quantity", "CERT_QUANTITY_INVALID", id="TC08"),
    pytest.param({"quantity": "6"}, "quantity", "CERT_QUANTITY_INVALID", id="TC09"),
    pytest.param({"quantity": "1.5"}, "quantity", "CERT_QUANTITY_INVALID", id="TC10"),
    pytest.param({"email": ""}, "contact-email", "CERT_EMAIL_REQUIRED", id="TC11"),
    pytest.param({"email": "sv005stl.test"}, "contact-email", "CERT_EMAIL_INVALID", id="TC12"),
    pytest.param({"delivery": None}, "delivery-method", "CERT_DELIVERY_REQUIRED", id="TC13"),
    pytest.param({"confirm": False}, "confirm-information", "CERT_CONFIRM_REQUIRED", id="TC14"),
])
def test_du_lieu_sai(page, data, field, code):
    before = page.history()
    page.fill(**data).submit()
    assert page.field_error(field) == code
    assert page.history() == before          # không tạo đơn mới


# Giá trị biên hợp lệ
@pytest.mark.parametrize("data", [
    pytest.param({"quantity": "1"}, id="TC15"),
    pytest.param({"quantity": "5"}, id="TC16"),
    pytest.param({"purpose": "other", "other": NOI_DUNG_10}, id="TC17"),
    pytest.param({"purpose": "other", "other": "a" * 500}, id="TC18"),
])
def test_bien_hop_le(page, data):
    page.fill(**data).submit()
    assert page.success_code() == "CERT_REQUEST_CREATED"
    newest = page.history()[0]
    assert newest["quantity"] == data.get("quantity", "1")
    if "other" in data:
        assert newest["purpose"] == data["other"]


def test_tc19_gui_hop_le_cho_xu_ly(page):
    before = len(page.history())
    page.fill(type="transcript", quantity="2", delivery="email").submit()
    assert page.success_code() == "CERT_REQUEST_CREATED"
    history = page.history()
    assert len(history) == before + 1
    assert history[0]["status_text"] == "Chờ xử lý"
    assert history[0]["type_text"] == "Giấy xác nhận kết quả học tập"


def test_tc20_o_muc_dich_khac_chi_hien_khi_chon_other(page):
    assert not page.find("other-purpose").is_displayed()
    page.fill(purpose="other")
    assert page.find("other-purpose").is_displayed()
    page.fill(purpose="employment")
    assert not page.find("other-purpose").is_displayed()


def test_tc21_nhap_lai_tren_form_moi(page):
    initial, history = page.values(), page.history()
    page.fill(purpose="other", other=NOI_DUNG_10, quantity="3", email="khac@stl.test")
    page.reset()
    assert page.values() == initial
    assert page.history() == history


def test_tc22_nhap_lai_sau_khi_bao_loi(page):
    initial, history = page.values(), page.history()
    page.fill(quantity="6", email="khac@stl.test").submit()
    page.reset()
    assert page.history() == history
    assert page.values() == initial


def test_tc23_gui_trung_loai_giay_dang_cho(page):
    page.fill().submit()
    before = page.history()
    page.fill().submit()
    assert page.error_code() == "CERT_REQUEST_DUPLICATE"
    assert page.history() == before


def test_tc24_khac_loai_giay_van_gui_duoc(page):
    page.fill(type="enrollment").submit()
    page.fill(type="tuition").submit()
    assert page.success_code() == "CERT_REQUEST_CREATED"


def test_tc25_lich_su_moi_nhat_len_tren(page):
    page.fill(type="enrollment").submit()
    first = page.history()[0]["code"]
    page.fill(type="tuition").submit()
    history = page.history()
    assert history[0]["type_text"] == "Giấy xác nhận học phí"
    assert history[1]["code"] == first


def test_tc26_lich_su_chi_hien_don_cua_minh(page, login_as):
    page.fill().submit()
    mine = {r["code"] for r in page.history()}
    other = {r["code"] for r in login_as("sv002").history()}
    assert "CERT-TEST-002" in other
    assert not mine & other


def test_tc27_huy_chon_khong(page):
    page.fill().submit()
    before = page.history()
    page.click_cancel().dismiss()
    assert page.open().history() == before


def test_tc28_huy_chon_dong_y(page):
    page.fill().submit()
    code = page.history()[0]["code"]
    page.click_cancel().confirm_cancel()
    assert page.success_code() == "CERT_REQUEST_CANCELLED"
    row = page.history()[0]
    assert (row["code"], row["status_text"], row["can_cancel"]) == (code, "Đã hủy", False)


def test_tc29_dang_ky_lai_sau_khi_huy(page):
    page.fill().submit()
    page.click_cancel().confirm_cancel()
    page.fill().submit()
    assert page.success_code() == "CERT_REQUEST_CREATED"


# sv001 có đơn đã hoàn thành, sv003 có đơn bị từ chối
@pytest.mark.parametrize("username, code", [
    pytest.param("sv001", "CERT-TEST-001", id="TC30"),
    pytest.param("sv003", "CERT-TEST-003", id="TC31"),
])
def test_khong_huy_duoc_don_da_xu_ly(login_as, username, code):
    page = login_as(username)
    row = next(r for r in page.history() if r["code"] == code)
    assert not row["can_cancel"]
    page.force_cancel(row["id"])
    assert page.error_code() == "CERT_CANCEL_NOT_ALLOWED"
    assert next(r for r in page.history() if r["code"] == code)["status"] == row["status"]


def test_tc32_khong_huy_duoc_don_cua_sinh_vien_khac(login_as, driver):
    target = next(r for r in login_as("sv002").history() if r["code"] == "CERT-TEST-002")
    login_as("sv005").force_cancel(target["id"])
    status = driver.execute_script("return performance.getEntriesByType('navigation')[0].responseStatus")
    assert status == 404
    after = next(r for r in login_as("sv002").history() if r["code"] == "CERT-TEST-002")
    assert after["status"] == "pending"


# ----- Sửa HTML để gửi giá trị ngoài danh sách -----
@pytest.mark.parametrize("name, old, field, code", [
    pytest.param("certificate-type", "enrollment", "certificate-type", "CERT_TYPE_INVALID", id="TC33"),
    pytest.param("purpose", "personal_file", "purpose", "CERT_PURPOSE_INVALID", id="TC34"),
    pytest.param("delivery-office", "office", "delivery-method", "CERT_DELIVERY_INVALID", id="TC35"),
])
def test_gia_tri_ngoai_danh_sach(page, name, old, field, code):
    before = page.history()
    page.fill().set_option_value(name, old, "abc").submit()
    assert page.field_error(field) == code
    assert page.history() == before


def test_tc36_giu_lai_gia_tri_hop_le_khi_co_loi(page):
    page.fill(type="tuition", purpose="other", other=NOI_DUNG_10, quantity="6",
              email="khac@stl.test", delivery="email").submit()
    values = page.values()
    assert values["type"] == "tuition"
    assert values["purpose"] == "other"
    assert values["other"] == NOI_DUNG_10
    assert values["email"] == "khac@stl.test"
    assert values["by_email"] and values["confirm"]


def test_tc37_doi_khoi_other_thi_khong_luu_noi_dung(page):
    page.fill(purpose="other", other="Nội dung không được lưu")
    page.fill(purpose="employment").submit()
    assert page.history()[0]["purpose"] == "Xin việc hoặc thực tập"


def test_tc38_chua_dang_nhap_bi_chuyen_ve_login(page, driver):
    driver.delete_all_cookies()
    page.open()
    assert driver.current_url.endswith("/login")


def test_tc39_khong_dung_student_id_tu_trinh_duyet(page, login_as, driver):
    before = len(login_as("sv006").history())
    page = login_as("sv005")
    page.fill()
    driver.execute_script(
        "document.getElementById('certificate-request-form')"
        ".insertAdjacentHTML('beforeend', '<input type=hidden name=student_id value=6>')")
    page.submit()
    assert page.success_code() == "CERT_REQUEST_CREATED"
    assert page.history()[0]["status"] == "pending"
    assert len(login_as("sv006").history()) == before


def test_tc40_gui_dong_thoi_chi_tao_mot_don(page, driver):
    page.fill()
    driver.execute_async_script("""
        const done = arguments[0];
        const form = document.getElementById('certificate-request-form');
        const send = () => fetch(form.action, {method: 'POST', body: new FormData(form)});
        Promise.all([send(), send(), send()]).then(() => done());
    """)
    pending = [r for r in page.open().history() if r["status"] == "pending"]
    assert len(pending) == 1


def test_tc41_lich_su_du_cac_cot(page):
    headers = [h.upper() for h in page.headers()[:8]]      # CSS hiển thị chữ in hoa
    assert headers == [h.upper() for h in ["Mã yêu cầu", "Loại giấy", "Mục đích", "Số bản", "Email liên hệ",
                                  "Hình thức nhận", "Ngày đăng ký", "Trạng thái"]]
