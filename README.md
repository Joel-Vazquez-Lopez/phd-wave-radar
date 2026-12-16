# PhD Wave Radar

When do PhD positions open? A timeline of every PhD position posted in Sweden since 2016 (more countries coming), with the positions open right now and where new ones are expected, refreshed weekly.

## Run locally

```bash
python3 -m venv .venv && .venv/bin/pip install -e "pipeline[dev]"
cd pipeline && ../.venv/bin/python -m radar.build --from 2016-01 --to 2026-12 --live
cd ../site && npm install && npm run dev
```
