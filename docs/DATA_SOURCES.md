# Knowledge Base — Recommended Data Sources

Picked to give you **every loader type** (XML, web scrape, PDF, CSV, REST API, Q&A pairs for evals),
while staying public, non-PHI, and licence-friendly. Check each site's terms and `robots.txt`
before scraping, and keep the scraper polite (≤ 1 req/s, identify a generic user agent).

| # | Source | Format | Use for | Licence / notes |
|---|---|---|---|---|
| 1 | **MedlinePlus Health Topics XML** — https://medlineplus.gov/xml.html | XML (bulk, ~1k topics) | Core consumer health KB | US NLM; topic summaries are public domain. Cleanest start. |
| 2 | **MedlinePlus web pages** — https://medlineplus.gov/healthtopics.html | HTML scrape | Practise scraping + boilerplate removal | Same as above; some linked content is third-party. |
| 3 | **CDC topic pages** — e.g. https://www.cdc.gov/diabetes/ , https://www.cdc.gov/flu/ | HTML scrape | Second web source, prevention content | US government, generally public domain. |
| 4 | **CMS "Medicare & You" handbook** — https://www.medicare.gov/medicare-and-you | PDF (~120 pages) | PDF parsing, tables, long documents | US government publication. |
| 5 | **CDC / NIH patient PDFs** (fact sheets, e.g. NIDDK) — https://www.niddk.nih.gov/health-information | PDF | Short PDFs with headings | Public domain (check per document). |
| 6 | **openFDA Drug Label API** — https://open.fda.gov/apis/drug/label/ | REST JSON | Medication info (live tool or ingest a top-200 subset) | Free; get an API key for higher limits. |
| 7 | **MedQuAD** — https://github.com/abachaa/MedQuAD | XML Q&A pairs (47k) | **Golden eval set** (sample ~40 that match your ingested topics) | CC BY 4.0. Some answer subsets were removed for copyright; use the ones with answers. |
| 8 | **Synthea** synthetic patients — https://synthetichealth.github.io/synthea/ | CSV | Fake patients/encounters for booking demos | Apache 2.0; fully synthetic, no PHI. |
| 9 | **CMS Doctors & Clinicians** — https://data.cms.gov/provider-data/topics/doctors-clinicians | CSV | Realistic provider directory (stretch) | Public. Contains real clinician names, so for the demo prefer the synthetic `providers.csv`. |
| 10 | **HealthCare.gov glossary** — https://www.healthcare.gov/glossary/ | HTML | Insurance/billing terms ("deductible", "copay") | US government. |
| 11 | **Your own synthetic clinic docs** — `data/sample/` | Markdown / CSV | Clinic FAQ, locations, providers: the "customer's private data" | Written for this project (fictional Northwind Health). |

### Suggested starter subset (keeps Phase 2 small)
- 10 chronic-condition topics end to end: diabetes, hypertension, asthma, COPD, heart failure, depression, flu, COVID-19, high cholesterol, back pain.
- MedlinePlus XML for those topics + their CDC pages + 2–3 NIDDK PDFs + the Medicare handbook + `data/sample/*`.
- ~40 MedQuAD questions on the same topics + 20 hand-written clinic questions → eval set.

> **Why a narrow topic set?** Eval quality beats KB size. A small, well-measured KB teaches more
> than 50k random pages, and it mirrors a real FDE pilot ("start with the top 10 intents").

### Avoid
- Real patient data, forums/Reddit health posts (PHI-ish, unreliable), WHO/Mayo/WebMD content (copyright/terms restrictions).
