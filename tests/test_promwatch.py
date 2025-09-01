import json
import os
import tempfile
from pathlib import Path

import importlib.util

SPEC = importlib.util.spec_from_file_location("promwatch", str(Path(__file__).resolve().parents[1] / "promwatch.py"))
promwatch = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(promwatch)  # type: ignore


def test_default_config_written(tmp_path: Path, monkeypatch):
    cfg_dir = tmp_path / ".config" / "promwatch"
    cfg_file = cfg_dir / "config.json"
    monkeypatch.setattr(promwatch, "CONFIG_DIR", str(cfg_dir))
    monkeypatch.setattr(promwatch, "CONFIG_FILE", str(cfg_file))
    cfg = promwatch.load_config()
    assert cfg["prometheus_url"] == promwatch.DEFAULT_PROM_URL
    assert cfg["alerts"] == {}
    assert cfg["poll_interval_seconds"] == 1800
    assert cfg_file.exists()


def test_validate_config_adds_missing_keys(tmp_path: Path, monkeypatch):
    cfg_dir = tmp_path / ".config" / "promwatch"
    cfg_file = cfg_dir / "config.json"
    cfg_dir.mkdir(parents=True)
    cfg_file.write_text(json.dumps({"alerts": {}}))
    monkeypatch.setattr(promwatch, "CONFIG_DIR", str(cfg_dir))
    monkeypatch.setattr(promwatch, "CONFIG_FILE", str(cfg_file))
    cfg = promwatch.load_config()
    promwatch.validate_config(cfg)
    reloaded = json.loads(cfg_file.read_text())
    assert "prometheus_url" in reloaded
    assert "poll_interval_seconds" in reloaded


def test_parse_eval_scalar_true():
    resp = {"status": "success", "data": {"resultType": "scalar", "result": [0, "1"]}}
    trig, lines = promwatch.parse_eval_result(resp)
    assert trig is True
    assert any("scalar=1" in ln for ln in lines)


def test_parse_eval_vector_false():
    resp = {"status": "success", "data": {"resultType": "vector", "result": []}}
    trig, lines = promwatch.parse_eval_result(resp)
    assert trig is False
    assert any("vector(empty)" in ln for ln in lines)
