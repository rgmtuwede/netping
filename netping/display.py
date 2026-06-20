from rich.table import Table
from rich.text import Text
from datetime import datetime

class Display:
    def __init__(self, console):
        self.console = console

    def print_header(self, hosts):
        self.console.print(f"[bold cyan]\U0001f310 NetPing Monitor[/] - {', '.join(hosts)}")
        self.console.print("[dim]Press Ctrl+C to stop\n[/]")

    def show_ping(self, result):
        host = result["host"]
        ts = result["timestamp"][:19]
        if result["success"]:
            lat = result["latency_ms"]
            if lat is not None:
                color = "green" if lat < 50 else "yellow" if lat < 150 else "red"
                bar = "\u2588" * min(int(lat / 10), 40)
                self.console.print(f"  [dim]{ts}[/] [{color}]{host:>20}  {lat:>7.1f}ms  {bar}[/]")
            else:
                self.console.print(f"  [dim]{ts}[/] [green]{host:>20}  OK[/]")
        else:
            self.console.print(f"  [dim]{ts}[/] [red]\u274c {host:>20}  TIMEOUT[/]")

    def show_summary(self, results):
        total = len(results)
        success = sum(1 for r in results if r["success"])
        latencies = [r["latency_ms"] for r in results if r["latency_ms"] is not None]
        avg = sum(latencies) / len(latencies) if latencies else 0
        loss = ((total - success) / total) * 100

        self.console.print(f"\n[bold]Summary:[/]")
        self.console.print(f"  Sent: {total} | Received: {success} | Loss: {loss:.0f}%")
        if latencies:
            self.console.print(f"  Latency: min={min(latencies):.1f}ms  avg={avg:.1f}ms  max={max(latencies):.1f}ms")

    def show_host_dashboard(self, host, data, stats):
        table = Table(title=f"\U0001f4ca {host}", show_lines=True, expand=True)
        table.add_column("Metric", style="bold")
        table.add_column("Value", justify="right")
        table.add_row("Uptime", f"{stats.get('uptime_pct', 0):.1f}%")
        table.add_row("Avg Latency", f"{stats.get('avg_latency', 0):.1f}ms")
        table.add_row("Min Latency", f"{stats.get('min_latency', 0):.1f}ms")
        table.add_row("Max Latency", f"{stats.get('max_latency', 0):.1f}ms")
        table.add_row("Packet Loss", f"{stats.get('loss_pct', 0):.1f}%")
        table.add_row("Checks", str(stats.get("total_checks", 0)))
        self.console.print(table)

    def show_history(self, data):
        if not data:
            self.console.print("[yellow]No historical data.[/]")
            return
        for d in data[-20:]:
            color = "green" if d["success"] else "red"
            lat = f"{d['latency_ms']:.1f}ms" if d.get("latency_ms") else "N/A"
            self.console.print(f"  [{color}]{d['timestamp'][:19]}  {lat}[/]")
