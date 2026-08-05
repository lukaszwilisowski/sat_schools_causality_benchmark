# SAT Schools Causality Benchmark

This repository supports an article about causal inference, DoWhy, and a meetup claim that a simple California SAT school dataset model could show no causal connection between school and SAT results.

## Repository Scope

This repository contains two different kinds of material:

1. **Empirical diagnostics on aggregate California school/SAT data.**
   These reproduce and stress-test a narrow `charter -> math_sat` graph. They are not a proof that schools, charter schools, teachers, peers, curriculum, or school choice do or do not matter.

2. **Synthetic demonstrations with known data-generating processes.**
   These are deliberately constructed counterexamples. They are not evidence about California schools. Their purpose is to show a logical failure mode: a weak aggregate estimate for a coarse label can coexist with real mechanisms when the measured treatment is not the mechanism of interest.

The release-facing reading of this repository should separate those two uses. The California results are real-data diagnostics. The synthetic results are explanatory demonstrations.

## Core Thesis

The article thesis is not that DoWhy is bad, that charter schools do not matter, or that schools definitely matter for every student. The thesis is narrower:

```text
A causal tool can produce a technically coherent estimate and still answer the wrong real-world question if the estimand, graph, and data level are mismatched.
```

The meetup result is a useful example only if it is read as an adjusted aggregate charter/SAT estimate. It becomes wrong when translated into:

```text
School does not matter.
```

The causal question must match the data level. The California data are school-level aggregates, so they can speak about average school outcomes under a specific graph. They cannot answer the parent-level question:

```text
Would this school help this student?
```

This parent-question mismatch is the main opening argument. A near-zero average effect can be compatible with a genuinely small average effect, but it can also hide conditional or individual effects that differ across students, schools, or contexts. The aggregate model cannot separate those stories.

The current empirical evidence points to a narrower and more defensible supporting conclusion:

```text
In this California aggregate dataset, FRPM/poverty composition and SAT participation/context are strongly associated with average SAT results, while charter status has little stable charter-specific signal once baseline and context variables are adjusted for.
```

That does not prove that charter schools are ineffective, that regular public schools are equivalent, or that school quality never affects individual students. It says the observed `charter -> math_sat` aggregate graph is too weak to support those claims.

The graph itself is also only one assumption set. In the recreated baseline, `pct_frpm` and `k12_enrollment` are treated as pre-treatment confounders, but some relationships may plausibly run partly in the other direction: charter status can affect enrollment, applicant composition, retention, or the observed FRPM mix. Controls are not neutral if they are partly downstream of the treatment.

DoWhy is useful here because it forces the assumptions into the open. It can formalize a causal graph, identify estimands, estimate effects, and run refutation checks. It is not a causality prover: if the graph is wrong, the data are too aggregated, or the estimand does not match the real question, the output can be technically valid and still answer the wrong thing.

## Dataset

The canonical data is now the `data/california_schools/` folder:

- `satscores.jsonl`: California SAT score aggregates for 2015-2016.
- `schools.jsonl`: school directory attributes, including charter status, location, school type, and enrollment metadata.
- `frpm.jsonl`: free/reduced-price meal eligibility and enrollment data, used as a rough socioeconomic proxy.
- `schema_summary.json`: compact table shape and column summary for quick inspection.

The only retained external real dataset is `data/star/`:

- `star.csv`: public Tennessee STAR student-year data, useful as a contrast for what stronger causal evidence looks like because class-size assignment was experimental.
- `star_documentation.html`: compact R dataset documentation for the STAR columns.

The old single CSV is intentionally not used by the code anymore. The cleaned demo in `california_schools_demo.py` keeps only the original `data/california_schools` parts, where the schema has `schools`, `satscores`, and `frpm` tables.

Current file shapes:

- `satscores.jsonl`: 2,269 rows and 11 columns.
- `schools.jsonl`: 17,686 rows and 49 columns.
- `frpm.jsonl`: 9,986 rows and 29 columns.
- SAT record types in `satscores.jsonl`: 1,749 school rows and 520 district rows.
- 1,250 school rows have complete SAT scores and nonzero grade 12 enrollment/test takers.
- 1,250 rows also join cleanly across SAT, school directory, and FRPM after normalizing SAT `cds` to a 14-character `CDSCode`.

Important columns:

- `satscores.rtype`: record type, where `S` is school and `D` is district.
- `satscores.cds`: County/District/School code. In this source data it can miss a leading zero, so the code uses `.str.zfill(14)` before joining.
- `satscores.sname`, `dname`, `cname`: school, district, and county names.
- `satscores.enroll12`: grade 12 enrollment.
- `satscores.NumTstTakr`: number of SAT test takers.
- `satscores.AvgScrRead`, `AvgScrMath`, `AvgScrWrite`: average SAT section scores.
- `satscores.NumGE1500`: count of test takers with combined score at least 1500.
- `schools.CDSCode`: 14-character school identifier.
- `schools.Charter`: charter indicator used in the original demo-style model.
- `frpm.Percent (%) Eligible FRPM (K-12)`: rough poverty/socioeconomic proxy.
- `frpm.Enrollment (K-12)`: K-12 enrollment proxy for school size.

Dataset limitations that matter causally:

- It is aggregate school-level data, not student-level data.
- It reports averages, not score distributions or student-level treatment effects.
- SAT taking is self-selected. A school with a different test-taking rate may have a different tested population.
- Scores for schools with fewer than 15 test takers are suppressed, which can induce selection bias.
- FRPM is useful but crude. It does not fully capture household income, parental education, prior ability, tutoring, language status, disability status, peer composition, curriculum, teacher quality, or test-day shocks.
- It is cross-sectional. There is no before/after outcome for the same student under different school conditions.
- Charter status is not random assignment. Families select into schools, schools select/retain students through many channels, and geography constrains choices.

## Analysis Structure

### 1. California Aggregate Diagnostics

The recreated baseline graph is:

- `charter -> math_sat`
- `pct_frpm -> charter`
- `pct_frpm -> math_sat`
- `k12_enrollment -> charter`
- `k12_enrollment -> math_sat`

The treatment is `charter`, not school identity, school quality, teacher quality, peer effects, curriculum, or fit for a particular student. The outcome is average school SAT math score among test takers, not an individual SAT result.

The baseline is useful because it makes the narrow causal question explicit:

```text
Across schools in this aggregate dataset, what is the estimated average charter-status effect on school-average math SAT under this graph?
```

That is not the same as:

```text
Would this school help this student?
```

The follow-up diagnostics add plausible observed-variable variants: SAT participation, county/context proxies, school-directory proxies, and outcome sensitivity checks. These are graph-sensitivity checks, not a final causal design.

### 2. Synthetic Demonstrations

The synthetic school example creates a known student-level data-generating process, then aggregates it. It is designed to demonstrate a possible failure mode:

```text
small aggregate charter estimate != no school mechanism exists
```

Because the synthetic process is controlled, it can show what happens when the measured label is not the causal mechanism. It should not be read as a claim that California schools follow the same process or that the true real-world school effect has the synthetic coefficient values.

### 3. Stronger Evidence As Contrast

`data/star/star.csv` is retained as a compact contrast for stronger causal evidence. STAR is not about SAT or charter schools, but it is useful because class-size assignment was experimental.

## Interpretation Guardrails

Avoid these conclusions:

- `DoWhy proved school does not matter.`
- `Charter schools do not matter.`
- `The California data prove school quality has no effect.`
- `The synthetic data prove the California result is false.`

The safer reading is:

```text
In this California aggregate dataset, FRPM/poverty composition and SAT participation/context are strongly associated with average SAT outcomes. Charter status has little stable charter-specific signal once plausible observed proxy sets are added. The meetup-style result should therefore be read narrowly as an aggregate charter/SAT estimate under a simplified graph, not as proof that school does not affect SAT results.
```

## Release Risk Framing

At 1x impact, a wrong meetup conclusion is mostly an educational mistake: people over-trust a library and under-specify a causal graph.

At 10x impact, the same mistake could affect parent decisions, school reputation, funding narratives, or policy arguments. The asymmetric risk is that a false "no effect" claim can discourage searching for school practices that help specific students. The reverse risk also exists: a false "school matters a lot" claim can overstate what this aggregate dataset can prove and ignore family, selection, and prior-ability confounding.

## Confidence Levels

High confidence:

- This dataset is aggregate, not student-level.
- DoWhy results depend on the supplied causal graph and assumptions.
- A simple three-node graph cannot rule out omitted confounding.
- Average SAT score is not the same causal question as "will this school help my child?"
- The SAT `cds` join key must be normalized to 14 characters before joining to `schools.CDSCode` and `frpm.CDSCode`.

Medium confidence:

- SAT participation rate is likely a major source of bias in school average comparisons.
- FRPM and enrollment improve the graph but do not solve student-level confounding.
- County, district, school type, and charter funding controls may materially change estimates.
- A better article should separate identification, estimation, refutation, and interpretation.

## Local Setup

Install dependencies:

```powershell
poetry install
```

Run the baseline DoWhy experiments:

```powershell
poetry run sat-causality-baseline
```

Run the California graph-sensitivity diagnostics:

```powershell
poetry run sat-causality-meetup-experiments
```

Run the synthetic school demonstration:

```powershell
poetry run sat-causality-synthetic-school
```

The scripts intentionally print verbose estimands, diagnostics, and result tables. The point is to make assumptions visible and reproducible, not to turn one graph into a broad causal proof.

## Docs

Release-facing docs:

- [Basic Statistics And Correlation Rules Of Thumb](STATISTICS.md): first-step descriptive, correlation, uncertainty, p-value, error-type, and regression heuristics for social/economic data before causal modeling.
- [Causality Rules Of Thumb](CAUSALITY.md): practical causal vocabulary, diagrams, and interpretation heuristics.
- [Metrics Guide](METRICS.md): explains correlation, coefficients, R2, OLS diagnostics, and DoWhy estimates used in the experiment discussion.
- [Article Plan From Final Findings](docs/10-article-plan.md): release-facing article structure, diagrams, result tables, wording rules, and final conclusions.

Generated result summaries:

- [Meetup Baseline Experiment Results](data/outputs/meetup_experiments/model_results.md): California graph-sensitivity diagnostics.
- [Synthetic School Experiment Results](data/outputs/synthetic_school/model_results.md): synthetic school demonstration results.

Historical planning notes, if kept in another branch or archive, are not required to interpret the release-facing results. They should be read as design history, not as preregistered empirical claims.

## Current Baseline Output

Verified with `poetry run sat-causality-baseline` using DoWhy 0.14 and the JSONL files in `data/california_schools/`.

The simple SAT proxy models use 1,250 school-level rows with complete SAT scores:

- Median grade 12 enrollment: 314.
- Median SAT test-taker rate: 0.507.
- Mean combined SAT score: 1426.5.
- Combined SAT score standard deviation: 180.0.

The joined charter/FRPM/enrollment model uses 1,250 joined school-level rows:

- Charter rows: 211.
- Non-charter rows: 1,039.
- Mean math SAT score: 481.2.
- Mean FRPM eligibility share: 0.559.
- Median K-12 enrollment: 1,460.

Initial estimates:

- `three_node_size_participation_score`: estimated effect of `large_school` on `sat_total` is about 80.12 points.
- `participation_with_size_backdoor`: estimated effect of `high_participation` on `sat_total`, adjusting for `large_school`, is about 60.79 points.
- `ge1500_share_with_participation_backdoor`: estimated effect of `high_participation` on `high_ge1500_share`, adjusting for `large_school`, is about 0.128.
- `charter_frpm_enrollment_math_sat`: estimated effect of `charter` on `math_sat`, adjusting for `pct_frpm` and `k12_enrollment`, is about -8.83 points.

These numbers should not be read as final school causal effects. The first three are toy proxy diagnostics. The charter result is the important recreated demo baseline: it is small in math-score units, but it relies on a graph with obvious omitted confounders and a non-random charter treatment.

Main conclusion from the meetup experiment follow-up:

```text
The strongest empirical pattern is that pct_frpm and participation/context controls matter a lot, while charter itself is unstable once model assumptions change.
```

In the OLS/HC3 diagnostics, the `math_sat` charter coefficient stays negative in the simpler baseline, participation, and environment variants, ranging from about `-7.18` to `-11.09` math SAT points. But it becomes fragile once weak school-directory proxy blocks are added:

- `school_factor_proxy_block_math_sat`: about `-0.01`
- `background_proxy_model_math_sat`: about `+2.09`

That movement does not prove the proxy-block models are correct. It means the simple charter coefficient may be absorbing a mixture of school type, funding/operation, enrollment shape, SAT participation, geography, and student composition. Once some of those observed proxies are represented separately, little stable charter-specific signal remains in the OLS diagnostics.
