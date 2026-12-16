# About the data

## Sources

- **Sweden** (`jobtech:` ids): Arbetsförmedlingen's open job-ad data, published through
  JobTech Dev (`historical.api.jobtechdev.se`, `jobsearch.api.jobtechdev.se`). Ads tagged
  with the occupation *Doktorand* (concept `Pgpp_B8P_wot`) from January 2016 onward.
- **Norway** (`nav:` ids): NAV's job-ad feed (`pam-stilling-feed.nav.no`), under NAV's
  terms for the API (arbeidsplassen.nav.no/vilkar-api). Only ads that are active at the
  weekly update are kept; closed ones are removed, as those terms require.
- **United States** (`program:` ids): application deadlines read by hand on each
  department's admissions page, listed with page and date in `data/reference/us_programs.csv`.
- **Visitors** (`user:` ids): positions added through the repository's issue form.

The dataset holds extracted fields, a link to the original ad and the first 300
characters of the ad text. It does not republish full ad texts.

## Files

- `data/processed/positions.jsonl`: every position, one JSON object per line.
- `site/public/data/positions.json`: positions from the last 18 months, plus the
  field and institution lists the site uses.
- `site/public/data/history.json`: one compact row per position (day of year, year,
  institution, fields, country, has deadline, days the ad was open).

## Fields in `positions.jsonl`

| Field | Meaning |
|---|---|
| `id` | source prefix + the source's id |
| `source` | `jobtech`, `nav`, `us_programs` or `user` |
| `kind` | `ad` (a formal job ad) or `program` (a yearly program deadline) |
| `title` | ad headline |
| `title_en` | English title (**machine-translated** with opus-mt when the ad isn't in English) |
| `snippet_en` | English snippet (**machine-translated**, same rule) |
| `verified` | `false` for visitor submissions and US deadlines not yet checked for this year |
| `institution_id` | our id for the university or institute, or `null` (e.g. industrial PhDs at companies) |
| `institution_name` | employer name as written in the ad |
| `country` | ISO country code of the employer |
| `fields` | research fields from `data/reference/fields.yaml` (**machine-generated**) |
| `lang` | `sv`, `no`, `da`, `fi`, `de`, `nl`, `en`, or e.g. `sv+en` (**machine-generated**) |
| `posted` | publication date |
| `deadline` | application deadline; from JobTech's field, or read from the ad text when that is missing (**may be machine-read**) |
| `url` | the ad on its source site |
| `apply_url` | the employer's application page, when given |
| `n_positions` | number of positions in the ad |
| `snippet` | first 300 characters of the ad text |

## How fields are assigned

Keyword lists in Swedish and English (`data/reference/fields.yaml`) score each ad's
title and opening text. Ads with no keyword match are compared with each field's
keyword list using the open multilingual model `intfloat/multilingual-e5-small`,
and get a field only when one clearly wins. About 4% of ads end up without a field.

## How to cite

PhD Wave Radar dataset, built from Arbetsförmedlingen / JobTech Dev and NAV open job-ad data,
version of the date in `site/public/data/positions.json` (`generated`).

## Translations and matching files

- `data/processed/translations.jsonl`: cached English translations, one per ad id.
- `site/public/data/embeddings.bin`: one int8 vector per position in `positions.json`
  (model `intfloat/multilingual-e5-small`), used by the site's interest matching.
- `site/public/data/fields_emb.json`: one vector per field.
