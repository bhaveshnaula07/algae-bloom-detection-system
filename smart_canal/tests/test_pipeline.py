"""End-to-end check: simulated nodes -> API -> ML risk -> alerts."""
from datetime import datetime, timedelta

from fastapi.testclient import TestClient

from backend.app import ORDER, app
from simulator.sim_core import STEP_MIN, generate

client = TestClient(app)
T0 = datetime(2026, 6, 1, 6, 0)


def stream(node, d):
    levels = []
    for i in range(len(d["ph"])):
        r = client.post("/api/readings", json={
            "node_id": node, "ts": (T0 + timedelta(minutes=STEP_MIN * i)).isoformat(),
            "ph": float(d["ph"][i]), "turbidity": float(d["turbidity"][i]),
            "dissolved_oxygen": float(d["do"][i])})
        assert r.status_code == 200
        levels.append(r.json()["level"])
    return levels


def test_bloom_detected_early_and_healthy_node_quiet():
    client.delete("/api/reset")
    assert client.get("/api/health").json()["model_loaded"]
    bloom = generate(700, dict(start=200, ramp=150, hold=150, decay=100), seed=7)
    quiet = generate(700, None, seed=8)
    lv_b, lv_q = stream("bloom", bloom), stream("quiet", quiet)

    first_alert = next(i for i, l in enumerate(lv_b) if ORDER[l] >= ORDER["MEDIUM"])
    first_visible = int((bloom["bloom"] >= 0.5).argmax())
    lead_h = (first_visible - first_alert) * STEP_MIN / 60
    print(f"\nrisk alert at step {first_alert}, bloom visible at step {first_visible}, lead time {lead_h:.1f} h")
    assert first_alert < first_visible, "should warn before the bloom is established"

    false_alarms = sum(ORDER[l] >= ORDER["MEDIUM"] for l in lv_q)
    print(f"healthy-node steps flagged MEDIUM/HIGH: {false_alarms}/{len(lv_q)}")
    assert false_alarms <= 0.02 * len(lv_q)
    assert any(a["type"] == "BLOOM_RISK" and a["node_id"] == "bloom" for a in client.get("/api/alerts").json())


def test_export_api_key_and_webhook(monkeypatch):
    import backend.app as m
    client.delete("/api/reset")
    sent = []
    monkeypatch.setattr(m, "notify", lambda a: sent.append(a))
    body = {"node_id": "t", "ph": 9.5, "turbidity": 5, "dissolved_oxygen": 3}
    monkeypatch.setenv("API_KEY", "secret")
    assert client.post("/api/readings", json=body).status_code == 401
    assert client.post("/api/readings", json=body, headers={"X-API-Key": "secret"}).status_code == 200
    assert {a["type"] for a in sent} == {"HIGH_PH", "LOW_DO"}   # threshold alerts reached the webhook
    monkeypatch.delenv("API_KEY")
    csv_text = client.get("/api/export/readings.csv").text
    assert csv_text.startswith("node_id,ts,ph") and ",9.5," in csv_text


def test_kafka_message_path_uses_same_logic():
    import backend.app as m
    client.delete("/api/reset")
    out = m.process({"node_id": "k", "ts": "2026-06-01T06:00:00+00:00", "ph": 7.5, "turbidity": 9, "dissolved_oxygen": 8})
    assert out["node_id"] == "k" and out["level"] == "WARMING_UP"
    assert out["ts"].startswith("2026-06-01T11:30")   # UTC converted to IST
