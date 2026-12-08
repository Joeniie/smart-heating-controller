from datetime import datetime
import importlib.util
from pathlib import Path


_LOGIC_PATH = Path(__file__).parents[1] / "custom_components" / "smart_heating_controller" / "logic.py"
_SPEC = importlib.util.spec_from_file_location("heating_logic", _LOGIC_PATH)
_LOGIC = importlib.util.module_from_spec(_SPEC)
assert _SPEC and _SPEC.loader
_SPEC.loader.exec_module(_LOGIC)
is_within_window = _LOGIC.is_within_window
normalize_source = _LOGIC.normalize_source


def test_normalize_recommended_source_values():
    assert normalize_source("Pelletkachel") == "pellet"
    assert normalize_source("Air Conditioning") == "air_conditioner"
    assert normalize_source("Airco") == "air_conditioner"
    assert normalize_source("unknown") is None
    assert normalize_source(None) is None


def test_regular_time_window():
    assert is_within_window(datetime.fromisoformat("2026-12-08T12:00:00"), "07:00:00", "21:00:00")
    assert not is_within_window(datetime.fromisoformat("2026-12-08T21:00:00"), "07:00:00", "21:00:00")
    assert not is_within_window(datetime.fromisoformat("2026-12-08T06:59:00"), "07:00:00", "21:00:00")


def test_overnight_and_all_day_windows():
    assert is_within_window(datetime.fromisoformat("2026-12-08T23:00:00"), "17:00:00", "06:00:00")
    assert is_within_window(datetime.fromisoformat("2026-12-08T05:59:00"), "17:00:00", "06:00:00")
    assert not is_within_window(datetime.fromisoformat("2026-12-08T12:00:00"), "17:00:00", "06:00:00")
    assert is_within_window(datetime.fromisoformat("2026-12-08T12:00:00"), "00:00:00", "00:00:00")
