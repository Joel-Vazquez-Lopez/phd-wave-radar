# About the data

## Source

Every record comes from Arbetsförmedlingen's open job-ad data, published through
JobTech Dev (`historical.api.jobtechdev.se` for past ads, `jobsearch.api.jobtechdev.se`
for current ads). We take ads tagged with the occupation *Doktorand*
(concept `Pgpp_B8P_wot`) from January 2016 onward. Arbetsförmedlingen publishes
these as open data; see jobtechdev.se for their terms of use.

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
| `id` | `jobtech:` + JobTech's ad id |
| `kind` | `ad` (a formal job ad) |
| `title` | ad headline |
| `institution_id` | our id for the university or institute, or `null` (e.g. industrial PhDs at companies) |
| `institution_name` | employer name as written in the ad |
| `country` | ISO country code of the employer |
| `fields` | research fields from `data/reference/fields.yaml` (**machine-generated**) |
| `lang` | `sv`, `en` or `sv+en` (**machine-generated**) |
| `posted` | publication date |
| `deadline` | application deadline; from JobTech's field, or read from the ad text when that is missing (**may be machine-read**) |
| `url` | the ad on Platsbanken |
| `apply_url` | the employer's application page, when given |
| `n_positions` | number of positions in the ad |
| `snippet` | first 300 characters of the ad text |

## How fields are assigned

Keyword lists in Swedish and English (`data/reference/fields.yaml`) score each ad's
title and opening text. Ads with no keyword match are compared with each field's
keyword list using the open multilingual model `intfloat/multilingual-e5-small`,
and get a field only when one clearly wins. About 4% of ads end up without a field.

## How to cite

PhD Wave Radar dataset, built from Arbetsförmedlingen / JobTech Dev open job-ad data,
version of the date in `site/public/data/positions.json` (`generated`).
