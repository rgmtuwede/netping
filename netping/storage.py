import json
from datetime import datetime, timedelta
from pathlib import Path

DATA_DIR = Path.home() / ".netping"

class PingStorage:
    def __init__(self):
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        self.hosts_file = DATA_DIR / "hosts.json"

    def save(self, result):
        host = result["host"].replace(".", "_").replace(":", "_")
        path = DATA_DIR / f"{host}.jsonl"
        with open(path, "a") as f:
            f.write(json.dumps(result) + "\n")

    def add_host(self, host, name=None):
        hosts = self._load_hosts()
        hosts[host] = {"name": name, "added": datetime.now().isoformat()}
        self.hosts_file.write_text(json.dumps(hosts, indent=2))

    def _load_hosts(self):
        if self.hosts_file.exists():
            return json.loads(self.hosts_file.read_text())
        return {}

    def get_monitored_hosts(self):
        files = list(DATA_DIR.glob("*.jsonl"))
        hosts = set()
        for f in files:
            host = f.stem.replace("_", ".")
            hosts.add(host)
        return sorted(hosts)

    def get_history(self, host, hours=24):
        host_key = host.replace(".", "_").replace(":", "_")
        path = DATA_DIR / f"{host_key}.jsonl"
        if not path.exists():
            return []
        cutoff = (datetime.utcnow() - timedelta(hours=hours)).isoformat()
        results = []
        for line in open(path):
            entry = json.loads(line)
            if entry.get("timestamp", "") >= cutoff:
                results.append(entry)
        return results

    def get_stats(self, host):
        history = self.get_history(host, hours=24)
        if not history:
            return {}
        total = len(history)
        success = sum(1 for h in history if h["success"])
        latencies = [h["latency_ms"] for h in history if h.get("latency_ms") is not None]
        return {
            "total_checks": total,
            "uptime_pct": (success / total * 100) if total else 0,
            "loss_pct": ((total - success) / total * 100) if total else 0,
            "avg_latency": sum(latencies) / len(latencies) if latencies else 0,
            "min_latency": min(latencies) if latencies else 0,
            "max_latency": max(latencies) if latencies else 0,
        }

    def export_all(self):
        data = []
        for f in DATA_DIR.glob("*.jsonl"):
            for line in open(f):
                data.append(json.loads(line))
        return sorted(data, key=lambda x: x.get("timestamp", ""))
