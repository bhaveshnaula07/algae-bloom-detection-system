import threading

import backend.app as m
from backend import demo


def test_demo_cycle_flags_only_the_bloom_node():
    m.reset_all()
    demo.run_cycle(m.process, m.reset_all, interval=0, stop=threading.Event(), steps=330)
    lv = {nid: st["level"] for nid, st in m.store.state.items()}
    assert lv["canal-km-12"] == "HIGH"
    assert lv["canal-km-04"] == "LOW" and lv["canal-km-21"] == "LOW"
    assert any(a["type"] == "BLOOM_RISK" and a["node_id"] == "canal-km-12" for a in m.store.alerts)


def test_config_and_health_endpoints():
    from fastapi.testclient import TestClient
    c = TestClient(m.app)
    assert c.get("/api/health").json()["model_loaded"]
    assert "demo_mode" in c.get("/api/config").json()
