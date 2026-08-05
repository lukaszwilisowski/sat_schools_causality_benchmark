# SAT Schools Causality Benchmark

This repository supports an article about causal inference, DoWhy, and a meetup claim that a simple California SAT school dataset model could show no causal connection between school and SAT results.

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

## Article Plan

1. Reproduce the meetup-style baseline.

   The key recreated graph is:

   - `charter -> math_sat`
   - `pct_frpm -> charter`
   - `pct_frpm -> math_sat`
   - `enrollment -> charter`
   - `enrollment -> math_sat`

   The local baseline includes this as `charter_frpm_enrollment_math_sat`. This is the model to focus on when discussing the meetup claim that the library "proved" school does not impact SAT results.

2. Explain what the graph actually claims.

   The treatment is `charter`, not school identity, school quality, teacher quality, peer effects, curriculum, or fit for a particular student. The outcome is average school SAT math score among test takers, not an individual SAT result.

3. Show why `charter -> math_sat` is not the same as "school does not matter".

   A small adjusted estimate, unstable estimate, or successful refuter does not prove "school has no causal effect." It may only show that one treatment proxy, graph, estimator, and aggregate dataset produced a small estimate under supplied assumptions.

   This is also where the parent-decision trap belongs:

   ```text
   no average difference -> school type does not matter -> my choice does not matter
   ```

   That chain is invalid because an average school-level estimate is not an individual or conditional treatment effect.

4. Analyze the California data with plausible observed-variable graph variants.

   Add county/context, school-directory proxies, enrollment shape, and SAT participation. Also test graph-direction concerns where possible, because `enrollment` and observed student composition may be consequences as well as causes. The main empirical pattern is that `pct_frpm` and participation/context controls matter a lot, while `charter` itself is unstable once assumptions change.

5. Explain what the poverty association can and cannot mean.

   Schools serving poorer populations have lower average SAT scores in this dataset. Plausible mechanisms include prior academic preparation, parental education, tutoring access, course availability, SAT participation selection, housing geography, school funding, teacher stability, peer composition, stress, work obligations, language background, and local opportunity. The dataset cannot decompose those mechanisms because it lacks student-level prior achievement, family background, instruction quality, teacher data, and individual SAT records.

6. Build a synthetic student-level dataset where school mechanisms really matter.

   The synthetic example will create known ground truth, then aggregate it to show how a simplified school-level graph can miss or distort real individual effects. This is the clean demonstration that a near-zero average effect can coexist with meaningful conditional or individual effects.

7. Generalize the lesson to a business example.

   A short `price -> churn` example can show a case where the aggregate framing may be the right business estimand: if a company raises prices for a population, it may care about total churn and revenue, not only one user's conditional response. The lesson is not that individual effects are always the target. The lesson is to choose the estimand deliberately.

8. Use stronger education evidence only as contrast.

   `data/star/star.csv` can be used as a compact example of why experimental or student-level evidence supports stronger causal claims than this California aggregate SAT file.

9. Concede only the question the evidence actually answers.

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

- Whether the exact meetup wording and metric were remembered correctly.
- Whether the synthetic data-generating process will produce the intended contrast on the first attempt.
- Whether this dataset can support any useful school-effect estimate beyond a critique of the original aggregate claim.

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

- [Basic Statistics And Correlation Rules Of Thumb](STATISTICS.md): first-step descriptive, correlation, uncertainty, p-value, error-type, and regression heuristics for social/economic data before causal modeling.
- [Causality Rules Of Thumb](CAUSALITY.md): practical causal vocabulary, diagrams, and interpretation heuristics.
- [Metrics Guide](METRICS.md): explains correlation, coefficients, R2, OLS diagnostics, and DoWhy estimates used in the experiment discussion.
- [Toy Proxy Models](docs/01-toy-proxy-models.md): explains why the first three exploratory models are not proof or disproof.
- [Meetup Baseline](docs/02-meetup-baseline.md): focuses on the charter/FRPM/enrollment model closest to the provided demo and the overclaim that DoWhy "proved" school does not impact SAT results.
- [Research Plan](docs/03-research-plan.md): zooms out to graph variants, better datasets, synthetic examples, and later business examples.
- [Dataset Search Plan](docs/04-dataset-search-plan.md): handoff plan for checking US and Polish education datasets.
- [Synthetic School Example](docs/05-synthetic-school-example.md): design for a synthetic student-level example showing how wrong aggregate graphs can mislead.
- [Meetup Baseline Experiments](docs/06-meetup-baseline-experiments.md): handoff plan for testing observed-variable graph variants on the California aggregate dataset.
- [Experiment Walkthrough](docs/07-experiment-walkthrough.md): step-by-step summary of every graph, metric, result, interpretation, and final conclusion.
- [Synthetic Experiments Only](docs/08-synthetic-experiments-only.md): focused explanation of the generated synthetic data, synthetic models, results, and conclusion.
- [Synthetic Price Churn Plan](docs/09-synthetic-price-churn-plan.md): plan for a compact final-chapter business example where `price -> churn` can be estimated at individual and aggregate levels.

## Current Direction

The California dataset remains useful as a critique of the meetup claim, not as a final proof dataset. The immediate plan is:

1. Use `data/california_schools` to show exactly what the recreated charter/SAT model can and cannot conclude.
2. Build the synthetic school example from [Synthetic School Example](docs/05-synthetic-school-example.md) to demonstrate, under known ground truth, how a simplified aggregate graph can miss or distort real school effects.
3. Use `data/star/star.csv` as an optional real-data contrast for stronger causal evidence.
4. Generalize the lesson briefly to business examples where the aggregate estimand may be appropriate, such as price changes and churn.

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
