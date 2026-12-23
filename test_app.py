from app import app

client = app.test_client()

def test_health_aluno_8455():
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.headers.get("X-Aluno-ID") == "aluno-8455"
    assert resp.get_json()["aluno"] == "aluno-8455"

def test_put_device_invalido_8455():
    resp = client.put("/devices/dev-8455", json={})
    assert resp.status_code == 400
    assert resp.headers.get("X-Aluno-ID") == "aluno-8455"

def test_put_device_valido_8455():
    resp = client.put("/devices/dev-8455", json={"nome": "sensor-sala"})
    assert resp.status_code == 200

def test_resumo_8455():
    resp = client.get("/resumo")
    assert resp.status_code == 200
    d = resp.get_json()
    assert d["device_id"] == "sensor-8455"
    assert d["duplicados_ignorados"] == 1
    assert d["enviados_dlq"] == 1
