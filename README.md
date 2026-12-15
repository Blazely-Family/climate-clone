# Climate Clone

A Home Assistant integration that gives a heater, purifier-heater or air conditioner **one combined climate entity**, built from the separate entities its integration provides: a climate entity, a fan and a power switch.

Some devices arrive in Home Assistant split in pieces. A fan heater might have a climate entity that only knows *off* and *heat*, while its fan speeds, auto, sleep and oscillation sit on a separate fan entity. Thermostat cards, HomeKit and voice assistants only look at the climate entity, so they never see the fan. Climate Clone merges the pieces into one climate entity that has everything, using Home Assistant's standard names so every card, bridge and voice assistant understands it.

The original entities are left untouched and keep working.

## Features it inherits

The clone carries every feature the linked entities offer, and nothing they don't. Each one is a small node in `features/`, and *Configure → Leave out* can switch any of them off.

| Feature | Where it shows | Comes from |
|---|---|---|
| Modes: **Off / Fan / Heat** (or whatever the climate offers) | the climate | climate on/off and fan on/off. Fan is added when a fan is linked |
| Temperature (target and room) | the climate | the climate |
| Room humidity | the climate | a humidity sensor you pick, or the climate's own |
| Fan speeds **auto / low / medium / high** | the climate | the fan's own presets of those names. Low/Medium/High fall back to percentages you set in Configure when the fan has none |
| **Sleep** preset | the climate | the fan's sleep or night preset (`sleep_wind` on Matter fans) |
| Swing **on / off** | the climate | the fan's oscillation |
| **Diffused airflow** | its own switch on the clone device | the fan's direction (reverse = diffused). A climate entity has no direction, so it gets its own switch. Some fans change direction by themselves while heating, and the switch follows |
| **Fan speed** 1 to top speed | its own number on the clone device | the fan's exact speed, for when Low/Medium/High is too coarse |

What the modes do on the device:

- **Off**: heat off and fan off. The power switch is left alone.
- **Fan**: power on, heat off, fan on.
- **Heat** (or Cool etc.): power on, climate set to that mode, fan on.

With no fan linked, the clone passes the climate's own modes, fan modes, presets and swing straight through.

## Setup

1. Install through HACS as a custom repository (category *Integration*), then restart Home Assistant.
2. *Settings → Devices & services → Add integration → Climate Clone.*
3. Give it a name and pick the climate entity, then optionally the fan, power switch and humidity sensor of the same device.

The clone gets its own device, shown under the original device. *Configure* lets you change the linked entities, leave out any feature, and set the fallback Low / Medium / High percentages.

## HomeKit and voice

**HomeKit Bridge.** Add the clone to a bridge and leave the original climate and fan out of it, so they don't show twice. In the bridge's entity options set the clone's accessory type to **Thermostat**. A new climate entity with fan speeds is bridged as a *Heater Cooler* by default, and that type has no fan-only mode. As a Thermostat, the Home app shows Off / Heat / Cool, and because the device has no real cooling, **Cool** drives the clone's **Fan** mode. Either type gets a fan speed slider (Low / Medium / High), an Auto fan switch and an Oscillate switch.

**Assist.** Home Assistant's built-in intents can turn the clone on and off, set its temperature and set its fan mode by name ("set the study heater fan to high"). They have no intent for swing or presets.

## How the code is laid out

The code is a small pipeline. Each file does one job and says so in its header.

```
custom_components/climate_clone/
  models.py       the shapes passed between stages: Settings, Facts, CloneState, Command, Call
  pipeline.py     the wiring: the readers, and FEATURES, the list of features
  hub.py          one per clone: listens to the linked entities, runs the pipeline, runs commands
  entity.py       base for the clone device's entities: device info, redraw on hub change
  climate.py      the climate entity: shows the hub's state, sends commands to the hub
  switch.py       one switch per feature that lives on a switch
  number.py       one number per feature that lives on a number
  config_flow.py  setup and Configure screens
  device.py       the clone's own device, linked under the source device
  readers/        one linked entity's state -> plain facts          read_x(state) -> XFacts
  features/       one file per feature: Feature(detect, show, writers, lives_on)
  shared/         names features share: fan preset names, speed steps, service calls
```

```
linked entities --readers--> Facts --each active feature's show--> CloneState --> hub --> climate, switches, numbers
card / HomeKit / voice --> Command --> hub --the feature's writer--> [Call, Call] --> the linked entities
```

To add a feature, write a file in `features/` (what it detects, what it shows, which commands it handles, and where it lives) and add it to `FEATURES` in `pipeline.py`. A feature that lives on its own entity gets one automatically.

## Tests

```
pip install pytest-homeassistant-custom-component
pytest -q
```

Every entity in the tests is made up.
