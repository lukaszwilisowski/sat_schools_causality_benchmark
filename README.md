# SAT Schools Causality Benchmark

This repository supports an article about causal inference, DoWhy, and a meetup claim that a simple California SAT school dataset model could show no causal connection between school and SAT results.

The working thesis is intentionally skeptical: DoWhy is not a magic causality prover. It can formalize assumptions, identify estimands from a causal graph, estimate effects, and run refutation checks. If the graph is wrong, the data are too aggregated, or the causal question is vague, the output can be technically valid under the supplied assumptions and still be a poor answer to the real question.

## Dataset

The file `SAT Report 2015-2016.csv` contains California Department of Education SAT results for 2015-2016, aggregated from College Board data. The rows are not individual students. They are school, district, county, and statewide aggregate records.

Current file shape:

- 2,334 rows and 14 columns.
- Record types: 1,754 school rows, 522 district rows, 57 county rows, and 1 statewide row.
- 1,731 rows have non-empty average reading, math, and writing scores.
- The year column contains only `1516`.

Important columns:

- `rtype`: record type, where `S` is school, `D` is district, `C` is county, and `X` is statewide.
- `sname`, `dname`, `cname`: school, district, and county names.
- `enroll12`: grade 12 enrollment.
- `NumTstTakr`: number of SAT test takers.
- `AvgScrRead`, `AvgScrMath`, `AvgScrWrit`: average SAT section scores.
- `NumGE1500`, `PctGE1500`: count and percentage of test takers with combined score at least 1500.

Dataset limitations that matter causally:

- It is aggregate data, so it cannot directly answer individual-student causal questions.
- It reports averages, not score distributions or student-level treatment effects.
- SAT taking is self-selected. A school with a different test-taking rate may have a different tested population.
- Scores for schools with fewer than 15 test takers are suppressed, which can induce selection bias.
- It has no direct columns for prior ability, family income, parental education, teacher quality, curriculum, peer composition, school resources, tutoring, disability status, language status, or test-day shocks.
- It is cross-sectional. There is no before/after outcome for the same student under different school conditions.

## Reproduction Plan

1. Recreate the meetup-style result with deliberately simple graphs.

   Start with three-node models resembling `school -> students -> results` plus `school -> results`. Because this dataset has no individual school assignment treatment, the baseline script uses observable proxies:

   - `large_school -> test_taker_rate -> sat_total`
   - `large_school -> sat_total`
   - `large_school -> high_participation -> high_ge1500_share`

   These are not final causal claims. They are weak baselines that make the assumptions explicit.

2. Check whether low estimated effects were interpreted correctly.

   Low effects, unstable estimates, or refutation checks do not prove "school has no causal effect." They may show that a particular estimand, under a particular graph, on aggregate data, produced a small or fragile estimate.

3. Challenge the graph and the causal question.

   A credible graph must consider confounders and mechanisms such as prior student ability, household income, parental education, school funding, teacher quality, curriculum, peer group, test preparation, student selection into SAT taking, and local environment. The current CSV mostly lacks these variables.

4. Build better prototypes.

   Possible next models:

   - Add county or district context as a rough proxy for geography and socioeconomic environment.
   - Model SAT participation separately from score, because the composition of test takers affects school averages.
   - Compare school-level, district-level, and county-level conclusions rather than mixing them.
   - Use external socioeconomic or school-quality data if it can be joined by school, district, county, or CDS code.

5. Reframe from average effect to student-specific effect.

   The article should distinguish average treatment effect from conditional or individual treatment effects. I disagree with the stronger claim that "impact on a single student is definitely greater than impact on the average." That can be true under heterogeneous effects, but it is not guaranteed. The defensible claim is narrower: an average can hide subgroups where the effect is positive, negative, or close to zero.

6. Bring in external evidence if this dataset cannot answer the question.

   If the California aggregate dataset is too weak, use scientific literature or a better dataset with student-level covariates, school assignment rules, lottery variation, panel data, or credible quasi-experimental design.

7. Concede only the question the evidence actually answers.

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

Medium confidence:

- SAT participation rate is likely a major source of bias in school average comparisons.
- County or district proxies may improve the graph but will not solve student-level confounding.
- A better article should separate identification, estimation, refutation, and interpretation.

Low confidence until tested:

- Whether the meetup result can be exactly recreated from the available CSV.
- Whether richer aggregate models will produce materially different estimates.
- Whether this dataset can support any useful school-effect estimate without external joins.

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

## Current Baseline Output

Verified with `poetry run sat-causality-baseline` after installing DoWhy 0.14.

The script uses 1,248 school-level rows with complete SAT scores:

- Median grade 12 enrollment: 316.
- Median SAT test-taker rate: 0.515.
- Mean combined SAT score: 1417.2.
- Combined SAT score standard deviation: 182.2.

Initial estimates:

- `three_node_size_participation_score`: estimated effect of `large_school` on `sat_total` is about 88.71 points.
- `participation_with_size_backdoor`: estimated effect of `high_participation` on `sat_total`, adjusting for `large_school`, is about 45.58 points.
- `ge1500_share_with_participation_backdoor`: estimated effect of `high_participation` on `high_ge1500_share`, adjusting for `large_school`, is about 0.069.

These numbers should not be read as school causal effects. They are diagnostics for fragile proxy models. The first two are also not "very low" in raw SAT-score units, which is an early reason to verify the original meetup graph and output metric before arguing against a half-remembered claim.

## Follow-Up Questions

1. What exact variables were on the meetup graph? Was the treatment literally school identity, school size, school type, or something else?
2. What output was described as "very low": the effect estimate, a p-value, a refuter result, or a model score?
3. What is the article's target causal question: policy-level average school effect, parent decision for one child, or critique of causal tooling misuse?
4. Are external datasets and academic papers acceptable, or should the article first stay entirely inside this CSV?
5. What tone do you want: technical rebuttal, accessible blog post, or strongly opinionated meetup response?
