# PhD Wave Radar

When do PhD positions open? This site puts every PhD position posted in Sweden since
2016 on one timeline. You can see what is open right now (and apply), when positions
usually appear in your field, and where new ones are expected in the coming months.
It is refreshed every Monday. The United Kingdom, the United States and the rest of
Europe are next.

## What the timeline shows

- **Grey dots**: past positions. Earlier years are laid onto the same calendar days, so
  every month shows what usually happens then. Choose which years with *Past years shown*.
- **Blue dots with a ring**: open now. Select one to read the ad and apply.
- **Dashed dots**: expected positions. For each university or country we take all past
  deadlines in the chosen years, sort them by calendar day and keep every *k*-th one
  (*k* = number of years). That is an average year, placed on the coming months. When a
  real ad appears near an expected one, it replaces it. Nothing is forecast from fewer
  than three years of data, or for employers with no ads in the last four months.
- **The soft wave** behind each row: how many positions closed in each week of the year,
  in past years.

## Run it locally

```bash
python3 -m venv .venv && .venv/bin/pip install -e "pipeline[dev]"
cd pipeline && ../.venv/bin/python -m radar.build --from 2016-01 --to 2026-12 --live
cd ../site && npm install && npm run dev
```

The first build downloads every ad since 2016 (about 20,000, roughly 15 minutes) into
`pipeline/.cache/`; later builds only refresh the last two months.

Tests: `cd pipeline && ../.venv/bin/pytest` and `cd site && npx vitest run`.

## Repository

- `pipeline/`: Python. Fetches ads, reads deadlines, fields, language and university,
  removes duplicates and writes the data files.
- `site/`: TypeScript + D3, a static site.
- `data/`: the public dataset and the reference lists (fields, universities).
  See [DATA_LICENSE.md](DATA_LICENSE.md).
- `.github/workflows/weekly.yml`: the Monday update and deploy to GitHub Pages.
