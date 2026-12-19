"""API test: ยิง HTTP ผ่าน TestClient แล้วตรวจ status code และ JSON ที่ตอบกลับ"""


def create(client, url="https://example.com/hello"):
    return client.post("/api/links", json={"url": url})


# ตัวอย่างที่เขียนให้แล้ว (จะถูกข้ามจนกว่า fixture client ใน conftest.py จะเสร็จ)
def test_healthz_ok(client):
    res = client.get("/healthz")
    assert res.status_code == 200
    assert res.json() == {"status": "ok", "database": "ok"}



def test_create_link(client):
    res = create(client)

    assert res.status_code == 201

    data = res.json()
    code = data["code"]

    assert len(code) == 6
    assert data["short_url"] == f"https://sho.rt/{code}"


def test_create_rejects_bad_url_with_422(client):
    res = create(client, "javascript:alert(1)")

    assert res.status_code == 422
    assert "http:// หรือ https://" in res.json()["detail"]


def test_redirect_307_and_count_click(client):
    original_url = "https://example.com/hello"
    res = create(client, original_url)

    code = res.json()["code"]

    redirect_res = client.get(f"/{code}", follow_redirects=False)

    assert redirect_res.status_code == 307
    assert redirect_res.headers["location"] == original_url

    link_res = client.get(f"/api/links/{code}")
    assert link_res.json()["clicks"] == 1


def test_unknown_code_is_404(client):
    api_res = client.get("/api/links/nope00")
    redirect_res = client.get("/nope00", follow_redirects=False)

    assert api_res.status_code == 404
    assert redirect_res.status_code == 404


def test_healthz_503_when_database_is_broken(client, tmp_path):
    client.app.state.service.repo.path = str(tmp_path)

    res = client.get("/healthz")

    assert res.status_code == 503

