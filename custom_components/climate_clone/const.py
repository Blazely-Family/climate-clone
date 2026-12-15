"""Names shared by every module: the domain, settings keys and their defaults.

Inputs: none. Outputs: constants only. Nothing here does any work.
"""

from __future__ import annotations

DOMAIN = "climate_clone"
NAME = "Climate Clone"

# Settings keys (stored in the config entry's options).
CONF_NAME = "name"
CONF_CLIMATE = "climate_entity"
CONF_FAN = "fan_entity"
CONF_POWER = "power_entity"
CONF_HUMIDITY = "humidity_entity"
CONF_LOW = "low_percentage"
CONF_MEDIUM = "medium_percentage"
CONF_HIGH = "high_percentage"
CONF_OFFER_SLEEP = "offer_sleep"
CONF_OFFER_SWING = "offer_swing"
CONF_OFFER_DIRECTION = "offer_direction"

# Defaults for the three named fan steps, as a percentage of the fan's top speed.
# On a 10-speed fan these land on speeds 2, 5 and 9.
DEFAULT_LOW = 20
DEFAULT_MEDIUM = 50
DEFAULT_HIGH = 90

# Names the clone shows. They are Home Assistant's standard names, so cards,
# HomeKit and voice all understand them.
FAN_AUTO = "auto"
FAN_LOW = "low"
FAN_MEDIUM = "medium"
FAN_HIGH = "high"
SPEED_STEPS = (FAN_LOW, FAN_MEDIUM, FAN_HIGH)
PRESET_NONE = "none"
PRESET_SLEEP = "sleep"
SWING_ON = "on"
SWING_OFF = "off"

# Fan directions. "reverse" is the back / diffused airflow on fans that have one.
DIRECTION_FORWARD = "forward"
DIRECTION_REVERSE = "reverse"

# Fan preset names that mean "auto" or "sleep" on the linked fan, lower case.
# Matter fans call sleep "sleep_wind"; others just "sleep".
FAN_AUTO_PRESETS = ("auto",)
FAN_SLEEP_PRESETS = ("sleep_wind", "sleep", "night")
