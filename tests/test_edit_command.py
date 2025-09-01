import json
import importlib.util
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("promwatch", str(Path(__file__).resolve().parents[1] / "promwatch.py"))
promwatch = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(promwatch)  # type: ignore


def make_cfg(tmp_path: Path):
    cfg_dir = tmp_path / ".config" / "promwatch"
    cfg_file = cfg_dir / "config.json"
    cfg_dir.mkdir(parents=True)
    cfg = {
        "prometheus_url": promwatch.DEFAULT_PROM_URL,
        "poll_interval_seconds": 10,
        "alerts": {
            "a1": {"expr": "up == 0", "comment": "desc", "acked": False, "created_at": promwatch.now_iso(), "last_triggered": None}
        },
    }
    cfg_file.write_text(json.dumps(cfg))
    return cfg, str(cfg_file)


def test_edit_expr_no_editor(monkeypatch, tmp_path: Path):
    cfg, cfg_file = make_cfg(tmp_path)
    monkeypatch.setattr(promwatch, "CONFIG_FILE", cfg_file)
    # Force choose_editor to return None
    monkeypatch.setattr(promwatch, "choose_editor", lambda: None)
    code = promwatch.edit_alert(cfg, promwatch.DEFAULT_PROM_URL, "a1", "expr", validate=False)
    assert code == 127


def test_edit_expr_empty_rejected(monkeypatch, tmp_path: Path):
    cfg, cfg_file = make_cfg(tmp_path)
    monkeypatch.setattr(promwatch, "CONFIG_FILE", cfg_file)

    def fake_edit(initial: str):
        return 0, "\n\n"

    monkeypatch.setattr(promwatch, "edit_in_editor", fake_edit)
    code = promwatch.edit_alert(cfg, promwatch.DEFAULT_PROM_URL, "a1", "expr", validate=False)
    assert code == 2


def test_edit_comment_updates(monkeypatch, tmp_path: Path):
    cfg, cfg_file = make_cfg(tmp_path)
    monkeypatch.setattr(promwatch, "CONFIG_FILE", cfg_file)

    def fake_edit(initial: str):
        return 0, "new description\n"

    monkeypatch.setattr(promwatch, "edit_in_editor", fake_edit)
    code = promwatch.edit_alert(cfg, promwatch.DEFAULT_PROM_URL, "a1", "comment", validate=False)
    assert code == 0
    loaded = promwatch.load_config()
    assert loaded["alerts"]["a1"]["comment"] == "new description"
