# SAT Schools Causality Benchmark

This repository supports an article about causal inference, DoWhy, and a meetup claim that a simple California SAT school dataset model could show no causal connection between school and SAT results.

The working thesis is intentionally skeptical: DoWhy is not a magic causality prover. It can formalize assumptions, identify estimands from a causal graph, estimate effects, and run refutation checks. If the graph is wrong, the data are too aggregated, or the causal question is vague, the output can be technically valid under the supplied assumptions and still be a poor answer to the real question.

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

## Reproduction Plan

1. Keep the first toy proxy models separate.

   Early exploratory models resembled `school -> students -> results` plus `school -> results`. Because this dataset has no individual school assignment treatment, the baseline script used observable proxies:

   - `large_school -> test_taker_rate -> sat_total`
   - `large_school -> sat_total`
   - `large_school -> high_participation -> high_ge1500_share`

   These are not the meetup baseline and should not be treated as proof or disproof. They are toy models that make weak assumptions visible.

2. Recreate the original demo direction more closely.

   The provided Databricks script models:

   - `charter -> math_sat`
   - `pct_frpm -> charter`
   - `pct_frpm -> math_sat`
   - `enrollment -> charter`
   - `enrollment -> math_sat`

   The local baseline now includes this as `charter_frpm_enrollment_math_sat`. This is the model to focus on when discussing the meetup claim that the library "proved" school does not impact SAT results.

3. Check whether "low effect" was interpreted correctly.

   A small adjusted estimate, unstable estimate, or successful refuter does not prove "school has no causal effect." It may only show that a particular treatment proxy, graph, estimator, and aggregate dataset produced a small estimate under the supplied assumptions.

4. Challenge the graph and causal question.

   A credible graph must consider confounders and mechanisms such as prior ability, household income, parental education, school funding, teacher quality, curriculum, peer group, test preparation, student selection into SAT taking, and local environment.

5. Build better prototypes.

   Possible next models:

   - Add county, district, school type, charter funding type, and geography as rough context variables.
   - Model SAT participation separately from score, because the composition of test takers affects school averages.
   - Compare unweighted school averages against test-taker-weighted averages.
   - Compare school-level and district-level conclusions instead of mixing them.
   - Use external socioeconomic or school-quality data if it can be joined by CDS code.

6. Reframe from average effect to conditional effect.

   The article should distinguish average treatment effect from conditional or individual treatment effects. A defensible claim is: an average can hide subgroups where the effect is positive, negative, or close to zero. The stronger claim that a single-student effect is always larger than an average effect is not guaranteed without a heterogeneous-effects model or better evidence.

7. Bring in external evidence if this dataset cannot answer the question.

   If the California aggregate dataset is too weak, use scientific literature or a better dataset with student-level covariates, school assignment rules, lottery variation, panel data, or credible quasi-experimental design.

8. Concede only the question the evidence actually answers.

   If every stronger design fails, the concession should not be "school does not impact SAT results in any way." It should be specific, for example: "I did not find evidence that this measured school-level proxy changes average SAT results in this dataset under these assumptions."

## 10x vs 1x Risk Check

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

Low confidence until tested:

- Whether the exact meetup graph and metric can be reconstructed from memory.
- Whether richer aggregate models will produce materially different estimates.
- Whether this dataset can support any useful school-effect estimate without external evidence.

## Local Setup

Install dependencies:

```powershell
poetry install
```

Run the baseline DoWhy experiments:

```powershell
poetry run sat-causality-baseline
```

The script intentionally prints verbose estimands and refuter output. The point is not to produce a final answer yet; the point is to make the assumptions visible and reproducible.

## Docs

- [Causality Rules Of Thumb](CAUSALITY.md): practical causal vocabulary, diagrams, and interpretation heuristics.
- [Toy Proxy Models](docs/01-toy-proxy-models.md): explains why the first three exploratory models are not proof or disproof.
- [Meetup Baseline](docs/02-meetup-baseline.md): focuses on the charter/FRPM/enrollment model closest to the provided demo and the overclaim that DoWhy "proved" school does not impact SAT results.
- [Research Plan](docs/03-research-plan.md): zooms out to graph variants, better datasets, synthetic examples, and later business examples.
- [Dataset Search Plan](docs/04-dataset-search-plan.md): handoff plan for checking US and Polish education datasets.
- [Synthetic School Example](docs/05-synthetic-school-example.md): design for a synthetic student-level example showing how wrong aggregate graphs can mislead.
- [Meetup Baseline Experiments](docs/06-meetup-baseline-experiments.md): handoff plan for testing observed-variable graph variants on the California aggregate dataset.

## Current Direction

The California dataset remains useful as a critique of the meetup claim, not as a final proof dataset. The immediate plan is:

1. Use `data/california_schools` to show exactly what the recreated charter/SAT model can and cannot conclude.
2. Use `data/star/star.csv` as a compact real-data contrast for stronger causal evidence.
3. Build the synthetic school example from [Synthetic School Example](docs/05-synthetic-school-example.md) to demonstrate, under known ground truth, how a simplified aggregate graph can miss or distort real school effects.
4. Later, generalize the lesson to business examples where DoWhy may be more directly useful, such as price changes and churn.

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

## Follow-Up Questions

1. What exact variables were on the meetup graph? Was the treatment literally school identity, charter status, school size, school type, or something else?
2. What output was described as "very low": the effect estimate, a p-value, a refuter result, or a model score?
3. Should the article primarily critique the original demo, or should it use the demo as a springboard for a better causal inference walkthrough?
4. Are external datasets and academic papers acceptable in the first version, or should version one stay entirely inside `data/california_schools/`?
5. What tone do you want: technical rebuttal, accessible blog post, or strongly opinionated meetup response?
