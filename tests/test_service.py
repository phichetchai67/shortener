"""unit test ของชั้น service: กฎทางธุรกิจ (ตรวจ URL, สร้างรหัส, นับคลิก)

ชั้น service ไม่รู้เรื่อง HTTP จึงเรียกฟังก์ชันตรงๆ ได้เลย ไม่ต้องเปิดเว็บเซิร์ฟเวอร์
"""

import pytest

from app.service import InvalidUrlError, LinkNotFoundError
from app.service.links import ALPHABET, CODE_LENGTH


# ตัวอย่างที่เขียนให้แล้ว: test เดียวรันกับข้อมูลหลายชุดด้วย parametrize
@pytest.mark.parametrize("url", ["http://example.com", "https://example.com/a?b=1"])
def test_create_accepts_http_and_https(service, url):
    link = service.create(url)  # Arrange + Act
    assert link.url == url  # Assert
    assert link.clicks == 0


@pytest.mark.parametrize(
    "url",
    [
        "",
        "example.com",
        "ftp://example.com",
        "javascript:alert(1)",
    ],
)
def test_create_rejects_non_http_url(service, url):
    with pytest.raises(InvalidUrlError, match="http:// หรือ https://"):
        service.create(url)


def test_new_code_has_six_allowed_characters(service):
    link = service.create("https://example.com")

    assert len(link.code) == CODE_LENGTH
    assert all(char in ALPHABET for char in link.code)


def test_follow_returns_url_and_counts_click(service):
    link = service.create("https://example.com")

    url1 = service.follow(link.code)
    url2 = service.follow(link.code)

    assert url1 == link.url
    assert url2 == link.url
    assert service.get(link.code).clicks == 2


def test_get_unknown_code_raises(service):
    with pytest.raises(LinkNotFoundError):
        service.get("nope00")
