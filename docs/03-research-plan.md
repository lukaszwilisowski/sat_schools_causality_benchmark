# Research Plan

This note zooms out from the current graph and decides what to do next.

The core article question is not only:

```text
What did this California charter/SAT model estimate?
```

The stronger question is:

```text
When can a causal inference library help, and when can a wrong or underspecified graph produce a misleading conclusion?
```

## Current Position

The meetup-style conclusion was too broad:

```text
DoWhy proved school does not impact SAT results.
```

The current recreated baseline supports only a narrow statement:

```text
In this aggregate California dataset, under a graph that adjusts only for FRPM share and K-12 enrollment, charter status has an estimated average effect of about -8.83 math SAT points.
```

Those two statements are not equivalent.

## Can The Current Dataset Support Better Graphs?

Yes, but only modestly.

The current `data/california_schools` data can support richer school-level graphs using variables such as:

- county
- district
- city
- latitude/longitude
- charter status
- charter funding type
- school type
- school status
- enrollment
- SAT participation rate
- FRPM share
- SAT section averages
- share of test takers scoring at least 1500

That means we can test whether the baseline is fragile under plausible graph changes.

But the dataset still cannot support the deeper claim:

```text
School quality does or does not affect individual students.
```

Missing variables include:

- prior student ability
- family income beyond FRPM proxy
- parental education
- tutoring
- motivation
- teacher quality
- peer ability distribution
- curriculum
- school admissions or retention behavior
- individual SAT participation decision
- individual SAT scores

So the current dataset is good for showing limits. It is not good for settling the real education question.

## Better Graphs For The Current Dataset

The current graph:

```text
charter -> math_sat
pct_frpm -> charter
pct_frpm -> math_sat
k12_enrollment -> charter
k12_enrollment -> math_sat
```

is too compressed.

A better observed-variable graph could be:

```text
location -> pct_frpm
location -> charter
location -> math_sat
pct_frpm -> math_sat
k12_enrollment -> charter
k12_enrollment -> math_sat
charter -> math_sat
```

Where `location` could be county, district, city, or coordinates.

Another possible graph:

```text
location -> pct_frpm
location -> charter
location -> k12_enrollment
pct_frpm -> math_sat
charter -> k12_enrollment
k12_enrollment -> math_sat
charter -> math_sat
```

This version treats school size partly as a consequence of being charter, not only as a confounder.

That distinction matters. If `k12_enrollment` is partly caused by `charter`, controlling for it may block part of the charter effect. If it is a prior cause of both charter status and SAT score, then controlling for it may be appropriate.

## Current Dataset Verdict

Use the California dataset for:

- reproducing the demo baseline
- showing that the broad claim is too strong
- showing how graph assumptions change interpretation
- showing missing-variable problems
- showing selection problems around SAT participation

Do not use it as the final dataset for:

- proving whether schools affect students
- estimating teacher or peer effects
- answering parent-level school choice questions
- making a strong policy conclusion

## External Dataset Directions

The local retained datasets after the search are:

- `data/california_schools/`: useful for critiquing the original aggregate SAT claim.
- `data/star/`: useful as a real experimental contrast.

Other leads are not retained locally unless a better file becomes available.

### SEDA

Stanford Education Data Archive is useful in principle for district/school-system achievement and opportunity analysis. In practice, the Stanford file host timed out during this search, including from the browser, so no SEDA files are retained locally. Even if downloaded later, it is still mostly aggregate rather than individual student causal evidence.

Possible later use:

- show aggregate achievement patterns
- compare geography, demographics, and achievement
- discuss what aggregate data can and cannot prove

### CRDC

Civil Rights Data Collection has school-level variables about access, courses, staff, discipline, climate, and enrollment. Only HTML landing/catalog pages were fetched locally, so they were removed. Revisit only if a real bulk CSV/ZIP can be downloaded and joined to outcomes.

Possible later use:

- add school opportunity variables
- analyze access to advanced courses, staffing, discipline, and school climate
- test whether richer school-level controls change conclusions

### NCES / HSLS

High School Longitudinal Study has student-level public-use data. This is closer to the real question because it follows students over time and includes student/background variables.

Best use:

- show what a better individual-level dataset looks like
- model student outcomes with background controls
- explain why privacy and public-use restrictions limit what can be released

### STAR

Tennessee STAR is a cleaner causal education example because it was an experiment around class size. It is not about SAT or charter schools, but it is excellent for showing what stronger causal evidence looks like.

Best use:

- contrast observational school-level data with experimental education data
- explain why randomization changes the strength of causal claims
- show a positive example where causal inference is better supported

## Business Usefulness Of DoWhy

DoWhy can be useful for business questions when:

- treatment is clear
- outcome is clear
- timing is clear
- confounders are measured
- the graph can be defended
- intervention meaning is realistic

Examples:

- price change -> churn
- onboarding change -> activation
- marketing campaign -> conversion
- support response time -> retention
- discount eligibility -> repeat purchase

But even there, DoWhy is not a proof machine. A bad graph can still produce a confident wrong estimate.

## Recommended Article Path

Use schools first because it is the motivating story.

Suggested sequence:

1. Recreate the meetup baseline.
2. Explain what the graph actually claims.
3. Show why `charter -> math_sat` is not the same as "school does not matter".
4. Build alternative plausible graphs from the current California data.
5. Show which important variables are missing.
6. Build a synthetic student-level dataset where school quality really matters.
7. Aggregate the synthetic data and show how a simplified graph can miss or distort the known true effect.
8. Then generalize to business examples such as price -> churn.

This sequence keeps the article grounded in the real meetup story, then expands into the general lesson.

## Immediate Next Work

Next docs:

```text
04-dataset-search-plan.md
```

Goal:

- create a handoff plan for another agent to investigate available school datasets in the US and Poland
- evaluate each dataset for causal usefulness, not just availability
- decide whether any real dataset can support a stronger school-quality analysis

Then:

```text
05-synthetic-school-example.md
```

Goal:

- design a synthetic data-generating process with students, teachers, peers, school quality, and SAT outcomes
- intentionally aggregate it
- run simple and richer graphs
- demonstrate how a wrong graph can produce a misleading result

Then, if needed:

```text
06-graph-variants.md
```

Goal:

- define 3-5 plausible graphs for the California dataset
- mark each variable as observed or missing
- decide which graphs we can actually test
- explain what conclusion each graph would and would not support
