# Article Plan From Final Findings

This is the release-facing writing plan for the article. It is not a preregistration document and not an internal work note. It summarizes the final claims, evidence, diagrams, result tables, and wording boundaries that should guide the article draft.

## Core Thesis

Use this as the article's central claim:

```text
A causal tool can produce a technically coherent estimate and still answer the wrong real-world question if the estimand, graph, and data level are mismatched.
```

The motivating mistake is:

```text
small aggregate charter/SAT estimate -> school does not matter
```

The correction is:

```text
The California model estimates one aggregate charter-status relationship under one graph. It does not answer whether a particular school would help a particular student.
```

## Evidence Map

| Source | What it supports | What it does not support |
| --- | --- | --- |
| California aggregate SAT data | The recreated `charter -> math_sat` graph is narrow, aggregate, and sensitive to graph/proxy choices. | Whether schools, teachers, peers, curriculum, or fit affect individual students. |
| DoWhy baseline | DoWhy makes the graph, estimand, estimate, and refuters explicit. | DoWhy does not prove broad real-world no-effect claims. |
| OLS/HC3 graph-sensitivity diagnostics | The charter coefficient moves under plausible observed proxy sets; FRPM/composition and participation/context dominate the observed pattern. | A final causal estimate of school quality or charter-school effectiveness. |
| Synthetic school data | A weak aggregate label effect can coexist with real student-level mechanisms when the label is not the mechanism. | Evidence about California schools or real charter effects. |
| STAR data | Experimental or student-level designs can support stronger causal claims than aggregate observational SAT averages. | A direct answer about SAT, charter schools, or California. |

## Safe Final Conclusion

Use this near the end of the article:

```text
In the California aggregate data, FRPM/poverty composition and SAT participation/context are strongly associated with average SAT outcomes. Charter status has little stable charter-specific signal once plausible observed proxy sets are added. Therefore the meetup-style result should be read narrowly as an aggregate charter/SAT estimate under a simplified graph, not as proof that school does not affect SAT results.
```

Then add:

```text
The synthetic experiment does not prove anything about California schools. It proves a logical point: a weak average effect for a coarse label can coexist with real mechanisms when the measured treatment is not the mechanism of interest.
```

## Article Structure

### 1. Opening: The Claim That Is Too Easy To Overread

Start with the meetup-style claim:

```text
The library proved school does not impact SAT results.
```

Immediately narrow it:

```text
The model did not estimate "school." It estimated charter status.
The outcome was not an individual SAT score. It was school-average SAT among test takers.
The data were not student-level. They were aggregate school rows.
```

Main opening point:

```text
The question parents care about and the question the graph estimates are different questions.
```

Recommended diagram:

```mermaid
flowchart LR
    parent[Parent question] --> individual[Would this school help this student?]
    model[Aggregate model] --> aggregate[Average charter/SAT estimate across schools]
    aggregate -. not the same .-> individual
```

### 2. Explain The Dataset Before Causality

Make the data level unavoidable before showing any causal estimate.

Key facts:

- `satscores.jsonl`: 2,269 rows, including 1,749 school rows and 520 district rows.
- Final complete school-level SAT table: 1,250 rows.
- Joined charter/FRPM/enrollment table: 1,250 rows.
- Charter rows: 211.
- Non-charter rows: 1,039.
- Outcome: school-average SAT among test takers.
- SAT `cds` must be normalized to 14-character `CDSCode` before joining.

Important limitations:

- aggregate school-level rows, not student records
- SAT taking is selected
- small-school scores are suppressed below the reporting threshold
- FRPM is a crude socioeconomic/composition proxy
- charter status is not randomly assigned
- timing is cross-sectional

Recommended diagram:

```mermaid
flowchart LR
    students[Students who take SAT] --> avg[School-average SAT]
    all[All grade 12 students] -. not fully observed in score .-> avg
    school[School row] --> avg
```

### 3. Show The Recreated Baseline Graph

Use the recreated graph:

```mermaid
flowchart LR
    frpm[pct_frpm] --> charter[charter]
    frpm --> math[math_sat]
    enrollment[k12_enrollment] --> charter
    enrollment --> math
    charter --> math
```

Plain-English translation:

- treatment: `charter`
- outcome: `math_sat`
- adjustment variables: `pct_frpm`, `k12_enrollment`
- unit: school
- outcome population: SAT test takers summarized to the school level

Baseline result:

```text
charter effect on math_sat: about -8.83 SAT math points
```

Safe interpretation:

```text
Under this aggregate graph, charter status is estimated at about -8.83 average SAT math points after adjusting for FRPM share and K-12 enrollment.
```

Unsafe interpretation:

```text
School does not matter.
```

### 4. Explain Why The Baseline Is Not The Parent Question

Use this contrast:

```text
Baseline question:
Across schools, does charter status change average SAT math after two aggregate adjustments?

Parent question:
Would this specific student do better at school A than school B?
```

Recommended diagram:

```mermaid
flowchart LR
    school_a[School A] --> potential_a[Student outcome under A]
    school_b[School B] --> potential_b[Student outcome under B]
    student[Same student] --> potential_a
    student --> potential_b
    potential_a -. comparison needed .-> potential_b
```

State the missing data:

- prior student achievement
- family background
- tutoring
- motivation
- course-taking
- teacher quality
- peer context
- school fit
- individual SAT participation
- individual SAT score

### 5. Show Graph Sensitivity

The California follow-up experiments ask:

```text
How stable is the charter coefficient when plausible observed proxy sets change?
```

Main `math_sat` OLS/HC3 pattern:

| Model | Charter estimate |
| --- | ---: |
| Raw-enrollment baseline | `-8.83` |
| Log-enrollment baseline | `-7.18` |
| Participation-aware model | `-11.09` |
| County FRPM environment proxy | `-10.11` |
| County fixed effects | `-8.82` |
| School-factor proxy block | `-0.01` |
| Background proxy model | `+2.09` |

Interpretation:

```text
The simple charter coefficient may be absorbing a mixture of school type, funding/operation, enrollment shape, SAT participation, geography, and student composition. Once some observed proxy blocks are represented separately, little stable charter-specific signal remains in the OLS diagnostics.
```

Important caveat:

```text
This does not prove the richer proxy-block graphs are correct. It shows sensitivity to reasonable observed-variable choices.
```

Recommended diagram:

```mermaid
flowchart LR
    graph1[Baseline graph] --> est1[-8.83]
    graph2[Participation/context] --> est2[-11 to -8]
    graph3[Directory proxy block] --> est3[near zero]
    graph4[Background proxy model] --> est4[+2.09]
    est1 --> caution[Cautious conclusion]
    est2 --> caution
    est3 --> caution
    est4 --> caution
```

### 6. Explain FRPM Without Turning It Into A Causal Story

Observed pattern:

```text
pct_frpm has a much stronger association with average SAT outcomes than charter status.
```

Use careful language:

```text
Schools serving poorer populations have lower average SAT scores in this dataset.
```

Do not say:

```text
FRPM causes lower SAT scores.
```

List possible mechanisms:

- prior academic preparation
- parental education
- tutoring access
- course availability
- SAT participation selection
- housing geography
- school funding
- teacher stability
- peer composition
- stress and work obligations
- language background
- local opportunity

Conclusion:

```text
FRPM is a strong aggregate composition/context signal. It is not a direct measurement of individual ability, school quality, or the exact mechanism by which scores differ.
```

### 7. Show What DoWhy Did Well

This section prevents the article from sounding like an attack on DoWhy.

DoWhy did useful work:

- encoded the graph
- identified the estimand under the graph
- estimated the effect
- ran refuters
- forced assumptions into the open

Use this sentence:

```text
The problem is not that DoWhy returned a number. The problem is reading a graph-conditioned estimate as if it answered a broader question than the graph, data, and treatment definition support.
```

Recommended diagram:

```mermaid
flowchart LR
    graph[Causal graph] --> estimand[Estimand]
    data[Aggregate data] --> estimate[Estimate]
    estimand --> estimate
    estimate --> narrow[Narrow claim under assumptions]
    narrow -. overread .-> broad[School does not matter]
```

### 8. Introduce The Synthetic Example As A Counterexample

Frame it carefully:

```text
The synthetic data are not evidence about California. They are a controlled counterexample to a reasoning pattern.
```

The reasoning pattern:

```text
small aggregate label effect -> no underlying mechanism
```

Synthetic setup:

- 120 schools
- 39,174 students
- 19,451 SAT takers
- SAT-taking rate: 0.497
- true `school_factors -> sat_score` coefficient: +38.50
- true `student_school_fit -> sat_score` coefficient: +27.50
- `charter` intentionally weakly correlated with school mechanisms

Key synthetic correlations:

```text
corr(charter, school_quality): -0.057
corr(charter, school_factors): -0.090
corr(frpm_proxy, avg_sat): -0.770
```

Recommended diagram:

```mermaid
flowchart LR
    school[School] --> factors[School factors]
    school --> fit[Student-school fit]
    school --> label[Charter label]
    factors --> score[Student SAT score]
    fit --> score
    label -. weak proxy .-> score
```

### 9. Present Synthetic Results At The Right Levels

Do not compare all coefficients as if they estimate the same thing.

Same-level aggregate comparison:

| Synthetic aggregate model | Treatment | Estimate |
| --- | --- | ---: |
| Naive aggregate charter | `charter` | `-3.32` |
| Participation aggregate charter | `charter` | `-9.27` |
| Background aggregate charter | `charter` | `-4.42` |
| Aggregate quality proxy | `school_quality_proxy` | `+13.38` |

Student-level mechanism comparison:

| Synthetic student model | Treatment | True coefficient | Estimated coefficient |
| --- | --- | ---: | ---: |
| School factors | `school_factors` | `+38.50` | `+38.64` |
| Student-school fit | `student_school_fit` | `+27.50` | `+27.14` |

Safe synthetic conclusion:

```text
At the aggregate level, charter is a weak label. A better aggregate school-mechanism proxy carries more signal. At the student level, when the true mechanisms are observed, the model recovers the known coefficients.
```

What the synthetic example proves:

```text
A simple aggregate model can estimate a small effect for a coarse school label while better mechanism variables carry signal.
```

What it does not prove:

```text
California schools have the same data-generating process.
The real school-effect coefficient is 38.50 points.
Charter schools are good or bad.
The California result is false.
```

### 10. Use STAR As A Brief Contrast

Keep this short. The article does not need to become a STAR article.

Point:

```text
Stronger causal claims usually need stronger designs: randomization, student-level records, longitudinal structure, or a clearly defended quasi-experiment.
```

STAR contrast:

- student-year/classroom data
- randomized class-size assignment
- reading/math outcomes
- not SAT
- not charter schools
- useful as a contrast for what better causal evidence looks like

Recommended diagram:

```mermaid
flowchart LR
    random[Randomized class assignment] --> class[Class size]
    class --> scores[Reading/math scores]
    background[Student background] --> scores
```

### 11. Close With The General Rule

Final lesson:

```text
Causal tools do not choose the question for us. They make a chosen question more explicit.
```

Closing contrast:

```text
Aggregate estimates are not bad by default.
Individual estimates are not always the goal.
The right level depends on the decision.
```

For schools:

```text
An aggregate charter/SAT estimate is not enough for an individual parent-level school-choice question.
```

For other domains:

```text
An aggregate estimand can be appropriate when the decision itself is aggregate, such as pricing, policy rollout, or population-level resource allocation.
```

## Best Diagrams To Include

Use these as the article's diagram set.

1. **Question mismatch diagram**
   Shows parent question vs aggregate model.

2. **Baseline causal graph**
   Shows `charter`, `pct_frpm`, `k12_enrollment`, and `math_sat`.

3. **Observed average vs individual outcome**
   Shows school average among SAT takers is not an individual potential outcome.

4. **Graph-sensitivity diagram**
   Shows estimates moving under plausible proxy sets.

5. **Hidden mechanisms diagram**
   Shows missing prior achievement, tutoring, family background, teacher quality, peer context, and school fit.

6. **Synthetic label vs mechanism diagram**
   Shows `charter` as a weak label and `school_factors` / `student_school_fit` as mechanisms.

7. **DoWhy workflow diagram**
   Shows graph -> estimand -> estimate -> narrow claim.

## Best Tables To Include

### California Baseline Summary

| Quantity | Value |
| --- | ---: |
| Joined school rows | `1,250` |
| Charter rows | `211` |
| Non-charter rows | `1,039` |
| Mean math SAT | `481.2` |
| Mean FRPM share | `0.559` |
| Median K-12 enrollment | `1,460` |
| Baseline charter estimate | `-8.83` |

### California Sensitivity Table

Use the `math_sat` OLS/HC3 table from section 5.

### Synthetic Level-Separation Table

Use the aggregate and student-level synthetic tables from section 9.

## Wording Rules

Prefer:

```text
Under this graph...
In this aggregate dataset...
The estimated charter-status relationship...
This does not answer the individual school-choice question...
The synthetic example demonstrates a failure mode...
```

Avoid:

```text
DoWhy proved...
School does not matter...
Schools definitely matter...
Charter has no effect...
FRPM causes SAT scores...
The synthetic data show what happens in California...
```

## Article Title Options

Use a title that emphasizes question mismatch, not a title that sounds like an anti-DoWhy or anti-charter piece.

Options:

- `When Causal Tools Answer The Wrong Question`
- `A Causal Estimate Is Only As Good As The Question`
- `DoWhy Did Not Prove School Does Not Matter`
- `The Estimand Mismatch Hidden In A School SAT Demo`
- `Causality, Aggregates, And The Wrong School Question`

Best title:

```text
When Causal Tools Answer The Wrong Question
```

Best subtitle:

```text
A California SAT example where the graph, data level, and real-world decision do not line up.
```

## One-Paragraph Abstract

```text
This article recreates a small causal-inference example using aggregate California school SAT data and DoWhy. The recreated graph estimates a narrow charter-status effect on school-average math SAT after adjusting for FRPM share and enrollment. That is not the same as proving that school does not affect SAT outcomes. The data are aggregate, SAT participation is selected, charter is only one school label, and important student-level mechanisms are missing. Graph-sensitivity diagnostics show that FRPM/composition and participation/context dominate the observed pattern while charter has little stable charter-specific signal. A synthetic student-level example then demonstrates the logical failure mode: a weak aggregate label effect can coexist with real mechanisms when the label is not the mechanism. The lesson is not that causal tools are bad, but that the estimand, graph, and data level must match the decision question.
```

## Final Checklist Before Publishing

- Make the first paragraph say what the article is not claiming.
- Define `charter`, `math_sat`, `pct_frpm`, and `SAT takers` before showing estimates.
- Always identify the unit of observation when showing a number.
- Label California results as empirical diagnostics, not final proof.
- Label synthetic results as demonstrations, not real-world evidence.
- Keep DoWhy criticism focused on interpretation, not the library.
- Include at least one graph showing the parent-question mismatch.
- Include at least one table showing graph sensitivity.
- Do not hide that richer proxy models are also imperfect.
- End with the estimand-matching lesson.
