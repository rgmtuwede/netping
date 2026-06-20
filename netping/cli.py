import click
from netping.monitor import PingMonitor
from netping.display import Display
from netping.storage import PingStorage
from rich.console import Console

console = Console()
display = Display(console)
storage = PingStorage()

@click.group()
def cli():
    """NetPing - Network monitoring dashboard"""
    pass

@cli.command()
@click.argument("hosts", nargs=-1, required=True)
@click.option("--interval", "-i", default=5, type=int, help="Check interval (seconds)")
@click.option("--count", "-c", default=0, type=int, help="Stop after N pings (0=continuous)")
def monitor(hosts, interval, count):
    """Continuously monitor hosts"""
    mon = PingMonitor()
    display.print_header(hosts)
    try:
        pinged = 0
        while count == 0 or pinged < count:
            for host in hosts:
                result = mon.ping(host)
                storage.save(result)
                display.show_ping(result)
            pinged += 1
            if count == 0 or pinged < count:
                import time
                time.sleep(interval)
    except KeyboardInterrupt:
        console.print("\n[dim]Monitoring stopped.[/]")

@cli.command()
@click.argument("host")
@click.option("--count", "-c", default=5, type=int)
def ping(host, count):
    """Ping a host"""
    mon = PingMonitor()
    results = []
    for i in range(count):
        result = mon.ping(host)
        results.append(result)
        display.show_ping(result)
        if i < count - 1:
            import time
            time.sleep(1)
    display.show_summary(results)

@cli.command()
def dashboard():
    """Show monitoring dashboard"""
    hosts = storage.get_monitored_hosts()
    if not hosts:
        console.print("[yellow]No monitoring data. Run 'netping monitor' first.[/]")
        return
    for host in hosts:
        data = storage.get_history(host, hours=1)
        stats = storage.get_stats(host)
        display.show_host_dashboard(host, data, stats)

@cli.command()
@click.argument("host")
@click.option("--hours", default=24, type=int)
def history(host, hours):
    """Show historical ping data"""
    data = storage.get_history(host, hours=hours)
    display.show_history(data)

@cli.command()
@click.argument("host")
@click.option("--name", default=None, help="Friendly name")
def add(host, name):
    """Add a host to monitor"""
    storage.add_host(host, name)
    console.print(f"[green]\u2705 Added {host} ({name or 'unnamed'})[/]")

@cli.command()
@click.option("--format", "fmt", type=click.Choice(["csv","json"]), default="csv")
@click.option("-o", "--output", default="ping_export")
def export(fmt, output):
    """Export ping data"""
    data = storage.export_all()
    if fmt == "json":
        import json
        path = f"{output}.json"
        with open(path, "w") as f:
            json.dump(data, f, indent=2)
    else:
        import csv
        path = f"{output}.csv"
        if data:
            with open(path, "w", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=data[0].keys())
                writer.writeheader()
                writer.writerows(data)
    console.print(f"[green]\U0001f4e6 Exported {len(data)} records to {path}[/]")

if __name__ == "__main__":
    cli()
