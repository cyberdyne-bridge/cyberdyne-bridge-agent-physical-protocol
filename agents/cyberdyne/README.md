# Cyberdyne Minecraft Agent Adapter

Reference adapter for a native Minecraft agent integrated through CPNC/CBAP.

```text
brain/                  legacy task/planning runtime
hand/node/server.js     Minecraft body implementation
plugins/                optional hot-pluggable modules
tools/                  local launch and validation scripts
smoke.py                adapter smoke test
```

## Integration

The direct brain–body Unix-socket path is a legacy interface. The recommended
path wraps the body through the CBAP adapter:

```text
agents/cyberdyne/brain/bridge_cbap.py
agents/cyberdyne/tools/启动大脑.sh
```

The CBAP device identifier is:

```text
mc://bot/DeepSeek
```

The direct legacy path is retained for compatibility and is not a second
control plane. Historical design notes are archived under
[`archive/legacy-notes/`](../../archive/legacy-notes/).

## Optional modules

`plugins/` contains self-contained, hot-pluggable modules with a `manifest.json`
and entry script. A module marked removable must restore any patched methods
when unloaded. Modules are optional extensions, not part of the CBAP protocol.

The read-only self-observation module records predicted vs. observed task state
to `logs/自我模型.jsonl` and must not alter task execution or veto decisions.

## Local validation

```bash
python3 agents/cyberdyne/smoke.py
```
