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
