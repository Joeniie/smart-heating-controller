from __future__ import annotations

from datetime import time

DOMAIN = "smart_heating_controller"
CONF_SOURCE_SENSOR = "source_sensor"
CONF_PELLET_CLIMATE = "pellet_climate"
CONF_AC_CLIMATE = "ac_climate"
CONF_PELLET_STATUS_SENSOR = "pellet_status_sensor"
CONF_START_TIME = "start_time"
CONF_END_TIME = "end_time"
CONF_TARGET_TEMPERATURE = "target_temperature"
DEFAULT_START_TIME = time(7, 0).isoformat()
DEFAULT_END_TIME = time(21, 0).isoformat()
DEFAULT_TARGET_TEMPERATURE = 20.0
