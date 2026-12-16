# PhD Wave Radar — design

Date: 2026-12-16 · Status: approved by owner 2026-12-16

## 1. Intent and why

Prospective PhD applicants anywhere in the world can't see *when* positions
appear. Cohort systems (US programs, UK CDTs) have fixed winter deadlines;
job-style systems (Sweden, Nordics, NL, DE, CH) post funded positions all
year in waves. Someone in Sweden in December panics that they've missed the
cycle when most local positions haven't been posted yet.

PhD Wave Radar is a public website that shows, per country, university and
topic, when PhD positions open and close across the year — from past years'
data — together with the positions open right now (click to apply) and
where positions are expected next. It is also the owner's (Joel's)
open-source portfolio piece for NLP PhD applications, so the NLP pipeline
and the published dataset matter, not just the UI.

## 2. Goals

- Anyone can filter by **countries** and **PhD topics** and see the year at a glance.
- One **dot per position** on a horizontally **scrollable timeline**
  (months across, countries as rows; can expand to universities), opening
  centred on **today**, spanning roughly the past 6 months to 18 months ahead.
- Three dot states:
  - **closed** (past years / past this year) — soft grey, small;
  - **open now** — colour + ring, clickable → card with title, university,
    country, topic, deadline, source, and **Apply ↗** linking to the original ad;
  - **expected** — forecast from past years, dashed outline. Clearly
    labelled as a forecast; never presented as a real ad; no Apply button.
    When a matching real ad is found, it replaces the forecast.
- Hovering an open dot shows a tail back to its posting date (how long ads stay open).
- Per-country/university summaries computed from data, e.g. "most past
  ads here closed Feb–Apr", "median open window 21 days", stable vs varying
  deadline pattern. **All such numbers are computed, never hard-coded.**
- Positions tagged with *kind*: formal ad · cohort program deadline ·
  professor recruiting (informal, e.g. "I'm taking students this cycle").
- Users can **add a position** by pasting a link; the pipeline extracts the
  fields, the user confirms, it appears immediately tagged "added by a
  user, not yet verified", with a **report** button. If the scraper later
  finds the same position at an official source it becomes verified.
  Duplicates are merged.
- **Email alerts**: user saves country + topic filters; gets an email when
  matching new positions appear (weekly digest).
- Public, versioned **dataset** (cleaned historical postings) in the repo.

## 3. Non-goals

- User accounts / logins (alerts via email + unsubscribe link only).
- Competing with FindAPhD etc. on completeness of the live list; the
  timing view is the core.
- Real-time updates; weekly cadence is fine (user submissions excepted).
- Covering every country at launch.

## 4. Anti-goals (failure even if it "works")

- Forecast dots or invented statistics that look like real positions or facts.
- Scraping that violates a site's terms or robots.txt (in particular **no
  LinkedIn scraping**). A takedown would kill the project.
- A generic "vibecoded" look (gradient hero, card grid, emoji headers,
  default Tailwind/shadcn feel). It should read like a crafted data-journalism
  piece.
- Colour as the only carrier of meaning (topic name always in legend/card).

## 5. Constraints

- **$0 running cost**; one maintainer; ship v1 ASAP.
- Data sources and their status:
  | Source | Access | Notes |
  |---|---|---|
  | University hiring systems (Varbi for most Swedish unis, others per country) and lab "open positions" pages | scrape, respecting robots/ToS | one adapter per *system* covers many unis |
  | National portals: JobTech historical + live ads (SE), AcademicTransfer (NL), jobs.ac.uk (UK), EURAXESS | open API / scrape where allowed | JobTech is the historical backbone for SE |
  | Mailing lists: Corpora-List, ACL announcements, LinguistList | public archives | many years of timestamped calls |
  | US/UK cohort programs | department admissions pages | yearly deadline, "stable" |
  | Bluesky | free open API | weekly search; professor posts |
  | X | paid API | **out** (owner: $0 budget) |
  | LinkedIn | **not scraped** | only via user-submitted links |
- Multilingual ads (English, Swedish, German, Dutch, French at least).
- Historical data needs ≥3 years per region for forecasts to mean anything;
  regions with less show history only, no forecast.

## 6. Approaches considered

1. **Weekly pipeline + static site (chosen).** Scheduled GitHub Actions job
   runs scrapers + NLP extraction, writes the dataset, rebuilds a static
   site. Two small serverless pieces for user submissions and email
   alerts. Cheap, robust, dataset public; weekly latency.
2. Full web app (DB + API + accounts + admin). Most flexible; hosting cost,
   much more build/maintenance, slower to first release.
3. No-code (Airtable/Notion + site builder). Fastest; can't do the custom
   timeline or NLP; weak portfolio value.

Chosen 1 by the owner; nothing in it blocks moving to 2 later.

## 7. Decided parts of the how

- **Owner's constraints: working and useful ASAP, and $0 running cost.**
- **Releases:**
  - **v1 (ASAP): Sweden only, end to end.** JobTech historical + live ads
    (plus Varbi pages where needed), extraction, dataset, and the website
    (timeline, filters, open-now cards with Apply, forecast). Schema,
    adapters and UI built so other countries plug in without rework.
  - **v2:** **all of Europe** + UK + US. Europe-wide coverage via EURAXESS,
    plus national portals for the big job-style systems (e.g. Jobbnorge for
    Norway, AcademicTransfer for NL, academics.de for DE; others as
    licences allow) and the shared university hiring systems (Varbi etc.).
    UK/US: cohort deadlines, jobs.ac.uk, CDTs. Also mailing lists, Bluesky,
    user submissions. Full Europe is a required scope item (owner).
  - **v3:** professor-recruiting detection, email alerts, more countries.
- **$0 stack:** GitHub Actions (free for public repos) for the weekly run;
  GitHub Pages (or Cloudflare Pages) for the site; extraction with rules +
  a small open multilingual model run inside the Action — **no paid LLM
  API**; no X (paid API). Submissions and alerts (v2/v3) must fit free
  tiers (e.g. Cloudflare Workers + D1, a free email-sending tier) or use a
  GitHub issue form as the submission path.
- **NLP extraction per record:** title, institution (linked to a canonical
  university list), country, hiring system (cohort / funded project /
  consortium), topic(s) from a fixed taxonomy, posted date, deadline, start
  term, kind, source URL, language. Deadlines extracted from text when not
  structured. Dedup across sources.
- **Colour (light mode, validated for CVD/normal-vision separation):**
  open-now default `#5b8fdb`; when filtered to 2–3 topics, topics use
  `#5b8fdb` / `#e8895a` / `#4fb38a`; closed = soft grey. Max 3 topic
  colours at once; beyond that, single colour + topic in card. Dark mode
  gets its own validated steps.
- **Forecast:** per country (× topic where data allows), from the
  distribution of past posting/deadline dates; displayed as dashed dots or
  a soft band with "expected ~N positions" wording.

## 7b. Calls made during review (Claude's calls; owner may override)

- **Past years on the timeline:** past years' positions are folded onto the
  calendar months shown (faint grey), so every month in view carries its
  history; a "years: 2021–2026" control limits which years are folded in.
  The site ships an aggregated per-country×topic×week history file plus
  only the individual records for the visible/open window; full records
  live in the dataset.
- **Dot position:** at the **deadline**; tail back to posting date on hover.
  No deadline (e.g. professor post) → placed at posting date, hollow-ringed
  "no deadline given".
- **What a "position" is:** one formal ad = one dot even if it offers
  several seats (card says "2 positions"). A cohort program = one dot per
  program per year at its deadline, marked "program deadline". Professor
  recruiting post = one dot, kind "professor recruiting".
  Forecast "expected ~N" counts ads, not seats.
- **Public dataset contents:** extracted fields + source URL + a short
  snippet. Full ad text published only from sources with open licences
  (e.g. JobTech); stored privately otherwise for re-extraction.
- **Submissions:** user pastes a link *or* the ad text (required for
  LinkedIn — the pipeline never fetches LinkedIn). Rate-limited per IP; an
  entry with 3 reports is auto-hidden and the maintainer is emailed.
- **US/UK coverage at launch:** CS, linguistics and related programs at
  roughly the top 100 US departments and all UK CDTs in AI/NLP/speech.

## 8. Left to the builder

- Frontend framework and plotting library; hosting for static site and
  serverless functions; email provider.
- Exact topic taxonomy (start: NLP/LLMs, Speech, Computer Vision,
  Computational Linguistics, General ML/AI, then broaden to all fields).
- Extraction model choice (rules + small classifier vs LLM API), within cost.
- Storage format of the dataset (e.g. Parquet/CSV + JSON for the site).
- Visual design system within the anti-goals above.
