"""Recognition, history and artwork endpoint tests (fake CLIP service)."""
from conftest import make_image_bytes


def upload(client, user, data=None, name="photo.jpg", content_type="image/jpeg"):
    data = make_image_bytes() if data is None else data
    return client.post("/recognize", headers=user["headers"], files={"file": (name, data, content_type)})


def test_recognize_requires_login(client):
    response = client.post("/recognize", files={"file": ("p.jpg", make_image_bytes(), "image/jpeg")})
    assert response.status_code == 401


def test_recognize_above_threshold_returns_artwork(client, user, fake_service):
    fake_service.matches = [(101, 0.91), (102, 0.55), (103, 0.40)]
    response = upload(client, user)
    assert response.status_code == 200
    body = response.json()
    assert body["recognized"] is True
    assert body["artwork"]["title"] == "Test Painting A"
    assert body["threshold"] == 0.70
    assert len(body["candidates"]) == 3


def test_recognize_below_threshold_returns_no_artwork(client, user, fake_service):
    fake_service.matches = [(101, 0.62), (102, 0.50), (103, 0.40)]
    body = upload(client, user).json()
    assert body["recognized"] is False
    assert body["artwork"] is None
    assert body["score"] == 0.62


def test_recognize_score_exactly_at_threshold_is_accepted(client, user, fake_service):
    fake_service.matches = [(101, 0.70), (102, 0.50), (103, 0.40)]
    assert upload(client, user).json()["recognized"] is True


def test_recognize_accepts_png(client, user, fake_service):
    response = upload(client, user, data=make_image_bytes("PNG"), name="p.png", content_type="image/png")
    assert response.status_code == 200


def test_recognize_empty_file_is_rejected(client, user, fake_service):
    assert upload(client, user, data=b"").status_code == 400


def test_recognize_non_image_is_rejected(client, user, fake_service):
    response = upload(client, user, data=b"this is plain text, not an image", name="a.jpg")
    assert response.status_code == 400


def test_recognize_file_over_10_mb_is_rejected(client, user, fake_service):
    response = upload(client, user, data=b"0" * (10 * 1024 * 1024 + 1))
    assert response.status_code == 413


def test_recognize_without_file_is_rejected(client, user):
    assert client.post("/recognize", headers=user["headers"]).status_code == 422


def test_recognition_is_saved_in_history(client, user, fake_service):
    fake_service.matches = [(102, 0.88), (101, 0.50), (103, 0.40)]
    upload(client, user)
    fake_service.matches = [(101, 0.60), (102, 0.50), (103, 0.40)]
    upload(client, user)
    history = client.get("/history", headers=user["headers"]).json()
    assert len(history) == 2
    assert history[0]["recognized"] is False and history[0]["artwork"] is None
    assert history[1]["recognized"] is True and history[1]["artwork"]["title"] == "Test Painting B"


def test_history_requires_login(client):
    assert client.get("/history").status_code == 401


def test_history_is_private_per_user(client, user, fake_service):
    upload(client, user)
    other_email = "other-" + user["email"]
    client.post("/auth/register", json={"name": "O", "email": other_email, "password": "Secret-123"})
    token = client.post("/auth/login", data={"username": other_email, "password": "Secret-123"}).json()["access_token"]
    other = client.get("/history", headers={"Authorization": f"Bearer {token}"})
    assert other.json() == []


def test_delete_own_history_item(client, user, fake_service):
    history_id = upload(client, user).json()["history_id"]
    assert client.delete(f"/history/{history_id}", headers=user["headers"]).status_code == 204
    assert client.get("/history", headers=user["headers"]).json() == []


def test_cannot_delete_other_users_history_item(client, user, fake_service):
    history_id = upload(client, user).json()["history_id"]
    other_email = "thief-" + user["email"]
    client.post("/auth/register", json={"name": "T", "email": other_email, "password": "Secret-123"})
    token = client.post("/auth/login", data={"username": other_email, "password": "Secret-123"}).json()["access_token"]
    response = client.delete(f"/history/{history_id}", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 404
    assert len(client.get("/history", headers=user["headers"]).json()) == 1


def test_history_limit_validation(client, user):
    assert client.get("/history?limit=0", headers=user["headers"]).status_code == 422
    assert client.get("/history?limit=101", headers=user["headers"]).status_code == 422


def test_artwork_list_and_detail(client, user):
    artworks = client.get("/artworks", headers=user["headers"]).json()
    assert len(artworks) == 3
    detail = client.get(f"/artworks/{artworks[0]['id']}", headers=user["headers"]).json()
    assert detail["description_en"] == "Test description"


def test_unknown_artwork_returns_404(client, user):
    assert client.get("/artworks/999999", headers=user["headers"]).status_code == 404


def test_artworks_require_login(client):
    assert client.get("/artworks").status_code == 401


def test_daily_artwork_is_stable_for_a_given_day(client, user):
    first = client.get("/daily?day=2026-12-25", headers=user["headers"]).json()
    second = client.get("/daily?day=2026-12-25", headers=user["headers"]).json()
    assert first["artwork"]["id"] == second["artwork"]["id"]
    assert first["day"] == "2026-12-25"


def test_daily_rejects_invalid_date(client, user):
    assert client.get("/daily?day=not-a-date", headers=user["headers"]).status_code == 422
