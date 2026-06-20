import subprocess
import platform
import re
from datetime import datetime

class PingMonitor:
    def __init__(self):
        self.is_windows = platform.system() == "Windows"

    def ping(self, host: str) -> dict:
        try:
            if self.is_windows:
                cmd = ["ping", "-n", "1", "-w", "3000", host]
            else:
                cmd = ["ping", "-c", "1", "-W", "3", host]

            result = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
            output = result.stdout

            latency = self._parse_latency(output)
            return {
                "host": host,
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "success": result.returncode == 0,
                "latency_ms": latency,
                "packet_loss": 0 if result.returncode == 0 else 100,
            }
        except (subprocess.TimeoutExpired, Exception) as e:
            return {
                "host": host,
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "success": False,
                "latency_ms": None,
                "packet_loss": 100,
                "error": str(e),
            }

    def _parse_latency(self, output: str):
        match = re.search(r"time[=<](\d+\.?\d*)", output)
        if match:
            return float(match.group(1))
        return None
