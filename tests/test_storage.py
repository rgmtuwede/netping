from netping.storage import PingStorage

def test_save_and_get(tmp_path, monkeypatch):
    monkeypatch.setattr("netping.storage.DATA_DIR", tmp_path)
    s = PingStorage()
    s.save({"host": "8.8.8.8", "timestamp": "2026-01-01T00:00:00Z", "success": True, "latency_ms": 10.5, "packet_loss": 0})
    history = s.get_history("8.8.8.8", hours=24*365)
    assert len(history) >= 1

def test_get_stats(tmp_path, monkeypatch):
    monkeypatch.setattr("netping.storage.DATA_DIR", tmp_path)
    s = PingStorage()
    for i in range(5):
        s.save({"host": "1.1.1.1", "timestamp": f"2026-01-01T00:00:0{i}Z", "success": True, "latency_ms": 10.0+i, "packet_loss": 0})
    stats = s.get_stats("1.1.1.1")
    assert stats["total_checks"] >= 5
    assert stats["uptime_pct"] == 100.0
