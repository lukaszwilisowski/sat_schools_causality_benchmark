# Dataset Search Plan

This doc is a handoff plan for another agent.

Goal:

```text
Find real school datasets in the US and Poland that could support a stronger causal analysis than the current California aggregate SAT example.
```

The task is not just to find data. The task is to judge whether each dataset can answer a causal question.

## Evaluation Criteria

For each candidate dataset, record:

- country and source institution
- access type: public download, public API, restricted research access, or unavailable
- unit of observation: student, school, district, municipality, county, region
- outcome variables: exam score, graduation, attendance, college entry, etc.
- treatment-like variables: school type, class size, teacher quality, curriculum, funding, intervention, policy, etc.
- possible confounders: prior ability, family background, poverty, location, school resources
- time structure: cross-sectional, panel, longitudinal, before/after
- privacy limitations
- join keys
- whether causal identification is plausible
- best possible causal question
- likely wrong conclusion if misused

Use this simple rating:

```text
A: Strong causal candidate
B: Useful observational candidate
C: Good descriptive/context dataset only
D: Not useful for this article
```

## US Dataset Leads

### SEDA

Source: Stanford Education Data Archive / Educational Opportunity Project.

Initial hypothesis:

```text
B or C
```

Why check it:

- public achievement and demographic data
- useful for geography and educational opportunity
- likely stronger than current California SAT file for aggregate patterns

Concerns:

- mostly aggregate
- probably not enough for individual student causal claims

Questions to answer:

- Is school-level data available, or only district/grade/cohort?
- Are measures longitudinal enough for before/after analysis?
- Can demographics and achievement be joined cleanly?
- What is the best causal question it can support?

### CRDC

Source: U.S. Department of Education Civil Rights Data Collection.

Initial hypothesis:

```text
B or C
```

Why check it:

- broad school-level data
- school access and opportunity variables
- possible variables: advanced courses, discipline, staff, enrollment, school climate

Concerns:

- school-level, not student-level
- many variables are outcomes or mediators, not clean treatments

Questions to answer:

- Can it be joined to achievement data?
- Does it include school conditions that plausibly precede outcomes?
- Are there policy/intervention variables?

### NCES HSLS:09

Source: National Center for Education Statistics High School Longitudinal Study.

Initial hypothesis:

```text
A or B
```

Why check it:

- student-level public-use data
- longitudinal high-school data
- includes student and family background variables

Concerns:

- public-use version may have limited school identifiers
- restricted version may be needed for detailed school joins

Questions to answer:

- Can we access enough variables publicly?
- Does it include math achievement and school-level context?
- Can we model school effects without restricted data?

### STAR

Source: Tennessee Student/Teacher Achievement Ratio experiment.

Initial hypothesis:

```text
A
```

Why check it:

- experimental education data
- strong example of causal evidence
- class size intervention is clear

Concerns:

- not SAT
- not school choice
- older dataset

Questions to answer:

- Which public version is easiest to use from Python?
- Can we use it as the "what stronger causal evidence looks like" contrast?

## Poland Dataset Leads

### KSDO / CIE Exam Results Map

Source: Krajowy System Danych Oświatowych / Centrum Informatyczne Edukacji.

Initial hypothesis:

```text
B or C
```

Why check it:

- public exam results for matura and egzamin ósmioklasisty
- school or territorial breakdown may be downloadable
- closer to Polish reader intuition

Concerns:

- likely aggregate
- may not include rich student background
- school-level averages have the same limitations as SAT averages

Questions to answer:

- Can results be downloaded as files, not only viewed on a map?
- What is the unit: school, gmina, powiat, województwo?
- Are school identifiers stable and joinable?
- Are distributions/medians available, or only averages?

### SIO / RSPO

Source: System Informacji Oświatowej / Rejestr Szkół i Placówek Oświatowych.

Initial hypothesis:

```text
B or C
```

Why check it:

- school registry
- school type, location, governance, status
- potential join source for Polish school metadata

Concerns:

- registry data is not outcome data
- may not include teacher quality or student ability

Questions to answer:

- Is there a public download or API?
- Which identifiers join to exam-results data?
- Are staffing, enrollment, or school-type variables available publicly?

### dane.gov.pl Education Datasets

Source: Polish Open Data portal.

Initial hypothesis:

```text
B, C, or D depending on dataset
```

Why check it:

- central portal for public datasets
- may include matura averages, school registry extracts, regional education stats

Concerns:

- datasets may be fragmented
- metadata quality may vary

Questions to answer:

- Which datasets include exam results by school or territory?
- Which include school-level covariates?
- Are historical years available?

### GUS / BDL

Source: Statistics Poland / Bank Danych Lokalnych APIs.

Initial hypothesis:

```text
C
```

Why check it:

- socioeconomic and regional context
- possible gmina/powiat-level confounders

Concerns:

- probably not school-level
- useful as context, not direct education microdata

Questions to answer:

- Can socioeconomic indicators be joined to school or exam data by territory?
- Which variables are useful: income, unemployment, urbanization, education levels?

## Search Output Format

For each dataset, produce a short entry:

```markdown
## Dataset Name

- Source:
- URL:
- Country:
- Access:
- Unit:
- Years:
- Outcomes:
- Treatments/proxies:
- Confounders:
- Join keys:
- Causal rating:
- Best causal question:
- Main limitation:
- Recommendation:
```

## Decision Rule

After the search, choose one of three paths:

1. **Use California only for critique, synthetic data for proof-of-concept.**
   Best if all real public datasets are aggregate or weak.

2. **Use a better US education dataset.**
   Best if HSLS or STAR is accessible enough for Python analysis.

3. **Use a Polish dataset for local relevance.**
   Best if KSDO/CIE/SIO data can be joined at school level with enough covariates.

The likely path is:

```text
California critique + synthetic demonstration + optional STAR/HSLS contrast
```

But the dataset search should verify that.

## Search Findings

This section records the checked US and Polish datasets against the causal-use criteria above. After trying the downloads, the retained local datasets are only:

- `data/california_schools/`
- `data/star/`

Failed, inaccessible, or causally weak downloads were removed from `data/`.

### Recommendation

Use this path:

1. Keep `data/california_schools/` as the critique dataset for the original meetup-style claim.
2. Use Project STAR as the real-data example of what a stronger causal education dataset looks like.
3. Do not retain SEDA, CRDC, or GUS matura files locally until a useful, directly analyzable file is available.
4. Treat Polish KSDO/Mapa Wynikow + RSPO as a possible future lead only if a school-level exam export with join keys can be obtained.

The public Polish and SEDA-style leads were disappointing for this repository: either the files could not be downloaded from the source host, or the available data were too aggregated to help the causal question.

### Local California Baseline

- Source: existing `data/california_schools/` files.
- Country: US.
- Access: local public-derived JSONL.
- Unit: school and district aggregate.
- Years: SAT 2015-2016, FRPM 2014-2015, school directory around 2015.
- Outcomes: SAT section averages, count scoring at least 1500.
- Treatments/proxies: charter, school size, SAT participation rate, school type, location, FRPM.
- Confounders: FRPM and geography are available; prior ability, family background, student selection, teacher quality, course-taking, and tutoring are missing.
- Join keys: SAT `cds` normalized to 14-character `CDSCode`; school directory/FRPM `CDSCode`.
- Causal rating: C for final causal claims, B for critique of weak causal claims.
- Best causal question: What does a simple aggregate charter/FRPM/enrollment graph estimate, and why is that not a proof that schools do not affect SAT outcomes?
- Main limitation: school-level aggregates and self-selected SAT takers.
- Recommendation: keep as the main critique dataset.

### SEDA

- Source: Stanford Education Data Archive / Educational Opportunity Project.
- URL: `https://edopportunity.org/opportunity/data/downloads/`
- Country: US.
- Access: listed as public downloads, but the Stanford file host timed out from both local shell and browser during this search.
- Unit: potentially school, district, county, geographic district depending file.
- Years: multi-year grade 3-8 achievement releases.
- Outcomes: achievement means and gaps, depending file.
- Treatments/proxies: demographic and socioeconomic covariates, not clean treatments.
- Confounders: demographic and socioeconomic covariates.
- Join keys: likely NCES/geographic identifiers, but not verified locally because downloads failed.
- Causal rating: B/C.
- Best causal question: descriptive achievement/context comparison if files can later be retrieved.
- Main limitation: inaccessible during this search; still aggregate, not student-level causal evidence.
- Recommendation: do not keep a local SEDA folder until the files actually download. If revisited, try only school pooled achievement, school covariates, and crosswalk files.

### CRDC

- Source: U.S. Department of Education Civil Rights Data Collection.
- URL: `https://civilrightsdata.ed.gov/data`
- Country: US.
- Access: public download/data tool, but only HTML pages were fetched locally; no useful bulk data file was retained.
- Unit: school and district aggregate.
- Years: biennial school years; current public pages emphasize 2021-22 and recent data.
- Outcomes: not primarily test scores. Includes access, opportunity, and climate variables such as enrollment, advanced courses, programs, staff, bullying/harassment, discipline, and disaggregated counts.
- Treatments/proxies: course access, AP/advanced programs, discipline policy exposure, staff availability, school climate, disability/EL service access.
- Confounders: enrollment composition by race/ethnicity, sex, disability, English learner status; can be joined to other district/school sources.
- Join keys: school/district identifiers from federal education systems; likely NCES/LEA/school IDs depending file.
- Causal rating: B/C.
- Best causal question: do schools with different access/climate conditions differ in later or external achievement outcomes, after joining outcomes and context?
- Main limitation: many variables are mediators or outcomes, not clean pre-treatment causes; no student-level outcomes.
- Recommendation: do not keep local CRDC HTML. Revisit only if a real CSV/ZIP file is downloaded and joined to achievement outcomes.

### HSLS:09

- Source: NCES High School Longitudinal Study of 2009.
- URL: `https://nces.ed.gov/surveys/hsls09/`
- Country: US.
- Access: public-use via NCES tools; restricted-use license for less-masked school information.
- Unit: student, with linked parent, teacher, counselor, and school administrator data.
- Years: base year 2009, follow-ups through high school/postsecondary years.
- Outcomes: algebra/math assessment, transcripts, coursetaking, graduation/postsecondary/workforce outcomes depending wave.
- Treatments/proxies: school context, course pathways, teacher/class context, STEM exposure, expectations, counseling, family/school inputs.
- Confounders: prior achievement proxy, student demographics, family background, parent survey, teacher survey, school administrator context.
- Join keys: public-use IDs are masked; restricted data needed for detailed school/location joins.
- Causal rating: A/B.
- Best causal question: conditional associations or quasi-causal models for course/school-context exposure and later outcomes among similar students.
- Main limitation: observational; public-use data suppresses or alters school-identifying information.
- Recommendation: best modern public student-level candidate, but use restricted access if the article needs credible school-level joins.

### Project STAR

- Source: Tennessee Student/Teacher Achievement Ratio experiment.
- URL: `https://vincentarelbundock.github.io/Rdatasets/doc/mlmRev/star.html`
- Country: US.
- Access: public, including R package mirrors and CSV mirrors.
- Unit: student-year/classroom.
- Years: kindergarten through grade 3, mid/late 1980s.
- Outcomes: reading and math scaled scores.
- Treatments/proxies: randomized class type: small, regular, regular with aide.
- Confounders: randomization is the key design feature; observed controls include student demographics, school type, teacher degree/experience, SES proxy in public mirrors.
- Join keys: student ID, school ID, teacher ID.
- Causal rating: A.
- Best causal question: effect of smaller class assignment on early-grade reading/math achievement.
- Main limitation: not SAT, not Poland, older cohort, early grades only.
- Recommendation: use as the strongest real-data contrast for "what causal evidence looks like."

Python-friendly CSV mirror header checked:

```text
rownames,id,sch,gr,cltype,hdeg,clad,exp,trace,read,math,ses,schtype,sx,eth,birthq,birthy,yrs,tch
```

### KSDO / Mapa Wynikow Egzaminow

- Source: KSDO / Centrum Informatyczne Edukacji, Mapa Wynikow Egzaminow.
- URL: `https://ksdo.gov.pl/nasze-systemy/mapa-wynikow/`
- Country: Poland.
- Access: public interactive map; KSDO page says results can be downloaded to a file, but no useful local export was obtained.
- Unit: map page describes wojewodztwo, powiat, and gmina; newer public descriptions also mention checking selected schools.
- Years: yearly exam data.
- Outcomes: exam count and average percent result for egzamin osmoklasisty and matura by subject/year.
- Treatments/proxies: school type, location, public/private/authority if joined to RSPO.
- Confounders: weak unless joined to RSPO and GUS/BDL territory context.
- Join keys: likely RSPO for school lookup and TERYT for territory; direct export schema still needs confirmation.
- Causal rating: B/C if school-level export is available; C if only territorial aggregates are downloadable.
- Best causal question: descriptive comparison of Polish exam outcomes by school/territory and school type.
- Main limitation: likely aggregate outcomes; no student background/prior achievement; downloadable schema not verified from static page.
- Recommendation: do not keep a placeholder dataset. Revisit only after manually exporting a school-level file and confirming RSPO/TERYT join keys.

### RSPO / SIO School Registry

- Source: Rejestr Szkol i Placowek Oswiatowych, SIO/CIE.
- URL: `https://api.rspo.gov.pl/`
- Country: Poland.
- Access: public search UI; API documentation is public, but API calls require Basic Auth and an access request.
- Unit: school/educational institution.
- Years: current and historical status fields.
- Outcomes: none.
- Treatments/proxies: school type, legal/public status, student category, education stages, vocational education, boarding, catchment, public/private/governing authority, location.
- Confounders: school size and location; limited direct SES.
- Join keys: `numerRspo`, `regon`, TERYT location codes.
- Causal rating: B/C as a join source, not an outcome dataset.
- Best causal question: after joining exam outcomes, compare school-type/governance/location associations with exam results.
- Main limitation: registry only; API credentials required for automated extraction.
- Recommendation: use as Polish school metadata if KSDO exports include RSPO IDs.

Useful `PlacowkaDTO` fields from the OpenAPI schema:

```text
numerRspo, dataZalozenia, dataRozpoczecia, nip, regon, liczbaUczniow,
nazwa, typ, statusPublicznoPrawny, etapyEdukacji, dataLikwidacji,
kategoriaUczniow, specyfikaSzkoly, zwiazanieOrganizacyjne,
czyPosiadaObwod, czyPosiadaInternat, czyDotacjaWPrzyszlymRoku,
ksztalcenieZawodowe, podmiotProwadzacy, wojewodztwo,
wojewodztwoKodTERYT, powiat, powiatKodTERYT, gmina, gminaKodTERYT,
miejscowosc, miejscowoscKodTERYT, ulica, geolokalizacja,
telefon, email, stronaInternetowa
```

### GUS / dane.gov.pl Matura Averages

- Source: GUS / Otwarte Dane.
- URL: `https://dane.gov.pl/pl/dataset/2621,srednie-wyniki-egzaminu-maturalnego`
- Country: Poland.
- Access: public file/API metadata.
- Unit: national aggregate.
- Years: annual.
- Outcomes: average matura result by formula, exam type, level, subject, sex, year.
- Treatments/proxies: none useful for school causal analysis.
- Confounders: none at school/student level.
- Join keys: none below country level.
- Causal rating: D for this article's school-effect question; C for broad context.
- Best causal question: national trend by subject/sex/formula.
- Main limitation: only `Polska` region in the checked file.
- Recommendation: remove from local data. It is not useful for school-level causal modeling.

Checked CSV header:

```text
nazwa_zmiennej;kraj;formula egzaminu;rodzaj_egzaminu;poziom_egzaminu;przedmiot;plec;typ_informacji_z_jednostka_miary;rok;wartosc;flaga
```

### Practical Next Steps

1. Add a small STAR loading script or notebook using the Rdatasets CSV mirror, then estimate the effect of `cltype` on `math`/`read` with school/grade controls.
2. Keep California for the critique of aggregate school-level causal overclaims.
3. If Polish relevance matters, manually use the Mapa Wynikow UI to export one matura and one egzamin osmoklasisty file, then inspect whether rows include `RSPO`, school name, TERYT, subject, year, number of takers, and average score.
4. If the exported Polish file has RSPO IDs, request RSPO API access or use a public export/search route to enrich schools with registry metadata.
5. Do not spend more time on GUS national matura averages, CRDC HTML pages, or inaccessible SEDA links.
