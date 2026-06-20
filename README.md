# NetPing 🌐

Network monitoring dashboard with ping, latency tracking, and uptime stats.

## Features
- Continuous ping monitoring for multiple hosts
- Real-time latency graph in terminal
- Uptime/downtime tracking
- Packet loss statistics
- Alert on host down
- Configurable check intervals
- Historical data export
- Rich terminal UI dashboard

## Installation
```bash
pip install -r requirements.txt
```

## Usage
```bash
netping monitor 8.8.8.8 google.com cloudflare.com   # Monitor hosts
netping ping 8.8.8.8 --count 10                      # Single ping test
netping dashboard                                     # Full dashboard view
netping history 8.8.8.8 --hours 24                    # Historical data
netping export --format csv -o ping_data.csv          # Export data
netping add 192.168.1.1 --name "Router"               # Add host with alias
```

## License
MIT
