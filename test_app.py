from app import app

client = app.test_client()

def test_health_aluno_8455():
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.headers.get("X-Aluno-ID") == "aluno-8455"
    data = resp.get_json()
    # Falha proposital para o Lab 2 (corrigir para aluno-8455 depois)
    assert data["aluno"] == "aluno-9999"

def test_put_device_invalido_8455():
    resp = client.put("/devices/dev-8455", json={})
    assert resp.status_code == 400
    assert resp.headers.get("X-Aluno-ID") == "aluno-8455"
