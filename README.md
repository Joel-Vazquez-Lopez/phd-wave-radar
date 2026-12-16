# PhD Wave Radar

When do PhD positions open? This site puts PhD positions on one timeline: what is open
right now (and where to apply), when positions usually appear in your field, and where
new ones are expected in the coming months. Describe what you want to research and it
ranks open positions by how well they fit; the matching runs in your browser and what
you type is not sent anywhere. Everything is shown in English (ads in other languages
are machine-translated). It is refreshed every Monday.

Coverage today:

| Country | What | From |
|---|---|---|
| Sweden | Every PhD ad since 2016, with expected positions | Platsbanken (JobTech open data) |
| Norway | PhD ads open now | NAV's public job-ad feed |
| United States | Application deadlines of PhD programs | Each department's admissions page, checked by hand |
| Anywhere | Positions people add | The "Add a PhD position" form (GitHub issue) |

Why not the UK or the rest of Europe yet: see [docs/sources.md](docs/sources.md). Each
source's terms were checked first, and the ones that don't allow reuse aren't used.

## Add or report a position

Use [Add a PhD position](../../issues/new?template=add-position.yml). Links on a
university or university hiring site appear with the next weekly update; others after a
maintainer adds the `approved` label. [Report a position](../../issues/new?template=report-position.yml)
if one is wrong or closed. A visitor-added position is hidden after reports from three different people; for other positions a maintainer looks into it.

## What the timeline shows

By default you see the wave and the open positions. *Show past and expected positions*
adds the rest:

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
