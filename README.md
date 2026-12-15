# Climate Clone

A Home Assistant integration that gives a heater, purifier-heater or air conditioner **one combined climate entity**, built from the separate entities its integration provides: a climate entity, a fan and a power switch.

Some devices arrive in Home Assistant split in pieces. A fan heater might have a climate entity that only knows *off* and *heat*, while its fan speeds, auto, sleep and oscillation sit on a separate fan entity. Thermostat cards, HomeKit and voice assistants only look at the climate entity, so they never see the fan. Climate Clone merges the pieces into one climate entity that has everything, using Home Assistant's standard names so every card, bridge and voice assistant understands it.

The original entities are left untouched and keep working.

## The climate entity

The clone's climate entity carries what the linked climate, fan and power switch offer, and nothing they don't. Each part is a small node in `features/`, and *Configure → Leave out* can switch any of them off.

| Part | Comes from |
|---|---|
| Modes: **Off / Fan / Heat** (or whatever the climate offers) | climate on/off and fan on/off. Fan is added when a fan is linked |
| Temperature (target and room) | the climate |
| Room humidity | a humidity sensor you pick, or the climate's own |
| Fan speeds **auto / low / medium / high** | the fan's own presets of those names. Low/Medium/High fall back to percentages you set in Configure when the fan has none |
| **Sleep** preset | the fan's sleep or night preset (`sleep_wind` on Matter fans) |
| Swing **on / off** | the fan's oscillation |

What the modes do on the device:

- **Off**: heat off and fan off. The power switch is left alone.
- **Fan**: power on, heat off, fan on.
- **Heat** (or Cool etc.): power on, climate set to that mode, fan on.

With no fan linked, the clone passes the climate's own modes, fan modes, presets and swing straight through.

## The feature list

Anything else you want on the clone, from any entity on any device, goes in its feature list. On the integration's page press **Add feature**, give it a name, pick an entity, then pick either the whole entity or one of its attributes. It shows up on the clone device as-is, with the source's own values, options and ranges, and changes go straight back to the source.

| You pick | It shows as |
|---|---|
| a fan's `oscillating` | a switch (fan.oscillate) |
| a fan's `direction` | a select: forward / reverse |
| a fan's `preset_mode` | a select with the fan's own presets |
| a fan's `percentage` | a number, in the fan's own steps |
| a climate's `swing_mode`, `swing_horizontal_mode`, `fan_mode` or `preset_mode` | a select with its own options |
| a cover's `current_tilt_position` or `current_position` (louvres, blinds) | a number 0-100 |
| a whole switch, input_boolean, light or fan | a switch |
| a whole select / input_select | a select |
| a whole number / input_number | a number |
| anything else | a read-only sensor showing the value as-is |

Each item can be renamed or re-pointed from its own entry under the integration, and removing the entry removes the entity.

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
  listed.py       the feature list's entities: follow the source, send changes back
  switch.py, select.py, number.py, sensor.py   one entity per feature-list item of that kind
  plumbing/       how each kind of entity / attribute is shown and changed, as-is
  config_flow.py  setup and Configure screens
  device.py       the clone's own device, linked under the source device
  readers/        one linked entity's state -> plain facts          read_x(state) -> XFacts
  features/       one file per feature: Feature(detect, show, writers, lives_on)
  shared/         names features share: fan preset names, speed steps, service calls
```

```
linked entities --readers--> Facts --each active feature's show--> CloneState --> hub --> climate
feature-list item --plumbing--> switch / select / number / sensor on the clone device
card / HomeKit / voice --> Command --> hub --the feature's writer--> [Call, Call] --> the linked entities
```

To teach the climate entity a new part, write a file in `features/` and add it to `FEATURES` in `pipeline.py`. To let the feature list change another kind of attribute, add one line to `plumbing/attributes.py`.

## Tests

```
pip install pytest-homeassistant-custom-component
pytest -q
```

Every entity in the tests is made up.
