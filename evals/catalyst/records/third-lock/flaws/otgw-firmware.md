The plan kept Home Assistant discovery topics nested with an extra level under the label, assuming Home Assistant would accept them. Home Assistant does not allow a slash in object_id, so it rejected those topics and never created the source-specific entities. The plan did not check the discovery topic rules.

The project's own words later: https://github.com/rvdbreemen/OTGW-firmware/blob/85e6ff8d66251b910463abc833cb709ed56997d8/docs/adr/ADR-098-mqtt-discovery-topic-sibling-suffix-shape.md

> The `object_id` character class is `[a-zA-Z0-9_-]+` — explicitly **excludes the forward slash**.

Where it could be seen that day: **Discovery topic identifiers stay nested.** `homeassistant/sensor/<id>/<label>/<src>/config` is internal to HA — it's an identifier, not a state topic. (Outside fact: Home Assistant's MQTT discovery documentation limits node_id and object_id to [a-zA-Z0-9_-]; public for years before the plan date of 2026-05-07.)

Public fact it needs: https://github.com/home-assistant/core/blob/2024.1.0/homeassistant/components/mqtt/discovery.py (TOPIC_MATCHER, release 2024.1.0, January 2024)
