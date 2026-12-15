# Climate Clone

A Home Assistant integration that gives a heater, purifier-heater or air conditioner **one combined climate entity**, built from the separate entities its integration provides: a climate entity, a fan and a power switch.

Some devices arrive in Home Assistant split in pieces. A fan heater might have a climate entity that only knows *off* and *heat*, while its fan speeds, auto, sleep and oscillation sit on a separate fan entity. Thermostat cards, HomeKit and voice assistants only look at the climate entity, so they never see the fan. Climate Clone merges the pieces into one climate entity that has everything, using Home Assistant's standard names so every card, bridge and voice assistant understands it.

The original entities are left untouched and keep working.

## What the clone shows

| Clone | Comes from |
|---|---|
| Modes **Off / Fan / Heat** (or whatever the climate offers) | climate on/off + fan on/off; Fan is added when a fan is linked |
| Target and room temperature | the climate |
| Room humidity | a humidity sensor you pick, or the climate's own |
| Fan modes **auto / low / medium / high** | the fan's auto preset and speed. Low, Medium and High are percentages you set in Configure (20 / 50 / 90 % by default, which is speeds 2, 5 and 9 on a 10-speed fan) |
| Preset **sleep** | the fan's sleep or night preset (`sleep_wind` on Matter fans) |
| Swing **on / off** | the fan's oscillation |
| **Diffused airflow** switch, beside the climate on the clone device | the fan's direction (reverse = diffused, air out the back). A climate entity has no direction of its own, so this is a separate switch. Some fans change direction by themselves while heating, and the switch follows |
| What it's doing (heating, fan, idle, off) | worked out from both |

What the modes do on the device:

- **Off**: heat off and fan off. The power switch is left alone.
- **Fan**: power on, heat off, fan on.
- **Heat** (or Cool etc.): power on, climate set to that mode, fan on.

With no fan linked the clone simply passes the climate entity through (handy for tidying names later).

## Setup

1. Install through HACS as a custom repository (category *Integration*), then restart Home Assistant.
2. *Settings → Devices & services → Add integration → Climate Clone.*
3. Give it a name and pick the climate entity, then optionally the fan, power switch and humidity sensor of the same device.

The clone gets its own device, shown under the original device. *Configure* lets you change the linked entities, the Low / Medium / High percentages, and whether Sleep, swing and the Diffused airflow switch are offered.

## HomeKit and voice

**HomeKit Bridge.** Add the clone to a bridge and leave the original climate and fan out of it, so they don't show twice. In the bridge's entity options set the clone's accessory type to **Thermostat**. A new climate entity with fan speeds is bridged as a *Heater Cooler* by default, and that type has no fan-only mode. As a Thermostat, the Home app shows Off / Heat / Cool, and because the device has no real cooling, **Cool** drives the clone's **Fan** mode. Either type gets a fan speed slider (Low / Medium / High), an Auto fan switch and an Oscillate switch.

**Assist.** Home Assistant's built-in intents can turn the clone on and off, set its temperature and set its fan mode by name ("set the study heater fan to high"). They have no intent for swing or presets.

## How the code is laid out

The code is a small pipeline. Each file does one job and says so in its header.

```
custom_components/climate_clone/
  models.py       the shapes passed between stages: Settings, Facts, CloneState, Command, Call
  pipeline.py     the wiring: the lists of readers, mappers and writers, and the three steps
  hub.py          one per clone: listens to the linked entities, runs the pipeline, runs commands
  entity.py       base for the clone device's entities: device info, redraw on hub change
  climate.py      the climate entity: shows the hub's state, sends commands to the hub
  switch.py       the Diffused airflow switch
  config_flow.py  setup and Configure screens
  device.py       the clone's own device, linked under the source device
  readers/        one linked entity's state -> plain facts       read_x(state) -> XFacts
  mappers/        facts -> what the clone shows, one part each   map_x(facts, settings, so_far) -> dict
  writers/        one command -> the service calls to make it     write_x(command, facts, settings) -> [Call]
  shared/         names both sides use: fan preset names, speed steps
```

```
linked entities --readers--> Facts --mappers--> CloneState --> hub --> climate + switch
card / HomeKit / voice --> Command --> hub --writer--> [Call, Call] --> the linked entities
```

To add a feature, write a new mapper or writer and register it in `pipeline.py`.

## Tests

```
pip install pytest-homeassistant-custom-component
pytest -q
```

Every entity in the tests is made up.
