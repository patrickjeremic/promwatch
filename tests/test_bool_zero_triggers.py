import importlib.util
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("promwatch", str(Path(__file__).resolve().parents[1] / "promwatch.py"))
promwatch = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(promwatch)  # type: ignore


def test_scalar_zero_does_not_trigger():
    resp = {"status": "success", "data": {"resultType": "scalar", "result": [0, "0"]}}
    trig, lines = promwatch.parse_eval_result(resp)
    assert trig is False
    assert any("scalar=0" in ln for ln in lines)


def test_scalar_one_triggers():
    resp = {"status": "success", "data": {"resultType": "scalar", "result": [0, "1"]}}
    trig, _ = promwatch.parse_eval_result(resp)
    assert trig is True


def test_vector_with_zero_value_does_not_trigger():
    resp = {
        "status": "success",
        "data": {
            "resultType": "vector",
            "result": [
                {"metric": {"__name__": "foo", "job": "test"}, "value": [0, "0"]},
            ],
        },
    }
    trig, lines = promwatch.parse_eval_result(resp)
    assert trig is False
    assert any("value=0" in ln for ln in lines)


essential_matrix = {
    "status": "success",
    "data": {
        "resultType": "matrix",
        "result": [
            {
                "metric": {"__name__": "bar", "job": "test"},
                "values": [[1, "0"], [2, "0"]],
            }
        ],
    },
}


def test_matrix_non_empty_with_all_zero_values_does_not_trigger():
    trig, lines = promwatch.parse_eval_result(essential_matrix)
    assert trig is False
    assert any("points=2" in ln for ln in lines)


def test_vector_with_one_nonzero_value_triggers():
    resp = {
        "status": "success",
        "data": {
            "resultType": "vector",
            "result": [
                {"metric": {"__name__": "foo", "job": "test"}, "value": [0, "0"]},
                {"metric": {"__name__": "foo", "job": "test2"}, "value": [0, "1"]},
            ],
        },
    }
    trig, _ = promwatch.parse_eval_result(resp)
    assert trig is True
