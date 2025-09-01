# promwatch

Small, dependency-free CLI to evaluate Prometheus alert-style expressions locally and send desktop notifications on Linux/macOS.

Features
- Add/remove/list/ack/unack alert expressions stored in ~/.config/promwatch/config.json
- Run loop polling Prometheus at a configurable interval with notifications
- Validates expressions on add (can skip with --no-validate)
- Prints evaluation results on each run loop iteration for observability
- Hot-reloads config before each iteration so you can add alerts without restart

Install
- Copy promwatch.py anywhere in your $PATH or keep it in this repo
- Python 3.8+

Usage
- Show help: `python3 promwatch.py --help`
- Configure endpoint: `python3 promwatch.py set-endpoint http://localhost:9090`
- Configure poll interval: `python3 promwatch.py set-interval 1800`
- Add alert: `python3 promwatch.py add wormhole_close 'max(wormhole_network_node_height{network="worldchain"}) - max(chain_head_block{app="worldchain_op_geth"}) < 50' -c 'within 50 blocks'`
- Run once: `python3 promwatch.py run --once`
- Run daemonized (Unix): `python3 promwatch.py run --daemon`

Environment variables
- PROMWATCH_PROMETHEUS_URL overrides the configured endpoint for a run.

Systemd user service
- Unit file: `~/.config/systemd/user/promwatch.service`
```
[Unit]
Description=Promwatch - Prometheus alert watcher
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
ExecStart=%h/.local/bin/promwatch run
Restart=on-failure
Environment=PYTHONUNBUFFERED=1

[Install]
WantedBy=default.target
```

Setup with systemd --user
1. Place promwatch.py in `~/.local/bin/promwatch` and make it executable
   - `install -Dm755 promwatch.py ~/.local/bin/promwatch`
2. Create the unit file above at `~/.config/systemd/user/promwatch.service`
3. Reload user daemon: `systemctl --user daemon-reload`
4. Enable: `systemctl --user enable --now promwatch.service`
5. Check logs: `journalctl --user -u promwatch.service -f`

Testing
- If you add pytest tests under tests/, run: `python3 -m pytest -q`

Notes
- Notifications use `notify-send` on Linux and `osascript` on macOS; falls back to stdout if unavailable
- Promwatch triggers when a query evaluates to a non-zero value. If you use bool comparisons in PromQL, 1 will trigger, 0 will not.
