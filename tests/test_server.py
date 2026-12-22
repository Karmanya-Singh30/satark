from fastapi.testclient import TestClient

from satark import server

server.checker.use_llm = False
client = TestClient(server.app)


def test_check_endpoint_returns_a_verdict_with_evidence():
    r = client.post("/api/check", json={"message": "Your electricity will be disconnected tonight. Call 9123400005", "sender": "9123400005"})
    assert r.status_code == 200
    d = r.json()
    assert d["level"] == "scam" and d["evidence"] and d["message"].startswith("Your electricity")


def test_empty_and_huge_messages_are_refused_politely():
    assert client.post("/api/check", json={"message": "  "}).status_code == 422
    r = client.post("/api/check", json={"message": "a" * 6000})
    assert r.status_code == 422 and "longer than" in r.json()["detail"]


def test_app_shell_manifest_and_share_target_are_served():
    assert client.get("/").status_code == 200
    m = client.get("/manifest.webmanifest").json()
    assert m["share_target"]["params"]["text"] == "text"
    assert client.get("/sw.js").status_code == 200
    assert client.get("/static/icon-192.png").status_code == 200


def test_status_reports_what_is_running():
    s = client.get("/api/status").json()
    assert s["text_model"] is True and s["local_ai"] is False
