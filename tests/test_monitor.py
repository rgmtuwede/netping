from netping.monitor import PingMonitor

def test_ping_localhost():
    m = PingMonitor()
    result = m.ping("127.0.0.1")
    assert result["host"] == "127.0.0.1"
    assert "success" in result
    assert "timestamp" in result

def test_ping_unreachable():
    m = PingMonitor()
    result = m.ping("192.0.2.1")  # TEST-NET, should timeout
    assert result["host"] == "192.0.2.1"
