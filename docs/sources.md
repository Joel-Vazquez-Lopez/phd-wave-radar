# Where the positions come from

Each source was checked for robots.txt and terms of use before any code was written. Checked 2026-12-16.

| Country | Source | Allowed? | Used |
|---|---|---|---|
| Sweden | Arbetsförmedlingen JobTech APIs (Platsbanken), historical and live | Open data, CC0 | Yes: all PhD ads since 2016 |
| Norway | NAV pam-stilling-feed (arbeidsplassen.no) | Terms allow republishing and statistics; inactive ads must be removed, apply links must go to the source | Yes: active PhD ads only, replaced every week. Uses the rotating public token unless `NAV_FEED_TOKEN` is set; a registered token needs an email to nav.team.arbeidsplassen@nav.no agreeing to the terms |
| United States | Department admissions pages | Read by hand, facts only (dates) | Yes: `data/reference/us_programs.csv`, each row with its page and check date |
| United Kingdom | jobs.ac.uk | Terms §2: no reproduction without permission | No. Needs written permission from jobs.ac.uk |
| United Kingdom | FindAPhD, Academic Positions, Nature Careers | robots.txt disallows or unclear | No |
| Europe | EURAXESS | robots.txt `Disallow: /jobs/*`, 403 to automated clients | No |
| Finland | Työmarkkinatori retrieval API | Needs an organisation's business ID and an approved activation form | Not yet |
| Denmark | Jobnet webservice (STAR) | Needs an agreement with STAR | Not yet |
| Germany | Bundesagentur für Arbeit Jobsuche | No documented public access for third parties | No |
| Netherlands | AcademicTransfer | Terms not yet checked | Not yet |
| Anywhere | Visitors, through the "Add a PhD position" issue form | Their own submission | Yes: auto-published for university domains, otherwise after review |
