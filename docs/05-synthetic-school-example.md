# Synthetic School Example

This doc designs a synthetic dataset to demonstrate the main article idea:

```text
A simple aggregate causal graph can produce a misleading conclusion even when school factors truly affect students in the underlying process.
```

This is not meant to prove the California result is wrong. It is meant to prove that the reasoning pattern is unsafe.

## Why Synthetic Data

The current California dataset is aggregate. It does not contain:

- individual student prior ability
- individual socioeconomic context
- school factors such as instruction, peers, resources, culture, and guidance
- student-level SAT participation decisions
- individual SAT scores

Synthetic data lets us create the hidden reality directly. Then we can aggregate it and test whether simplified graphs recover or miss the true effect.

That makes it ideal for an article about wrong graphs and overclaiming.

## Core Story

We create students assigned to schools.

Each student has:

- prior ability
- student socioeconomic context
- motivation
- tutoring access

Each school has:

- school factors

Each school also sits in a group context:

- school environment socioeconomic context

SAT score is generated from both student and school factors.

Then we aggregate to school averages and pretend we only have weak school-level data, similar to the California example.

## True Data-Generating Graphs

We should keep two versions of the first diagram because individual and aggregate questions are not the same.

### Individual-Level Framing

This asks why one student's SAT score changes. `student_ses` is individual. `school_environment_ses` is the broader environment around the school. The environment shapes school-side factors, but it does not directly cause the individual SAT score unless we leave mechanisms unmodeled.

```mermaid
flowchart LR
    school_environment_ses --> school_choice
    school_environment_ses --> school_factors
    student_ses --> prior_ability
    student_ses --> tutoring
    student_ses --> school_choice
    prior_ability --> school_choice
    prior_ability --> sat_score
    motivation --> sat_score
    tutoring --> sat_score
    school_choice --> school
    school --> school_factors
    school_factors --> sat_score
```

Important: school truly matters in this world through:

- `school_factors`: a single block for hard-to-measure school-side mechanisms. It includes teaching quality, teacher stability, curriculum, useful learning time, peer environment, resources, course access, counseling, test prep, leadership, scheduling, safety, discipline policy, attendance routines, special programs, and local shocks.

`school_environment_ses` is kept separate because it is a group/environment variable. It can strongly shape who attends the school and what school factors are available, but in the individual graph we avoid using it as a direct SAT cause.

### Aggregate-Level Framing

This asks why a school's average SAT score changes. Now the target is `avg_sat`, so `avg_student_ses` is a population/composition variable. `school_environment_ses` is broader than the enrolled students and can shape both composition and school factors.

```mermaid
flowchart LR
    school_environment_ses --> avg_student_ses
    school_environment_ses --> school_factors
    avg_student_ses --> avg_prior_ability
    avg_student_ses --> avg_tutoring
    avg_student_ses --> sat_participation_rate
    school --> school_factors
    avg_prior_ability --> avg_sat
    avg_tutoring --> avg_sat
    sat_participation_rate --> avg_sat
    school_factors --> avg_sat
```

But families also select into schools, so naive comparisons are confounded.

## Variables To Simulate

Student-level variables:

- `student_id`
- `school_id`
- `student_ses`
- `prior_ability`
- `motivation`
- `tutoring`
- `sat_takes_test`
- `sat_score`

School-level variables:

- `school_id`
- `school_quality`
- `school_environment_ses`
- `school_factors`
- `charter`
- `location_wealth`
- `enrollment`

Aggregated variables:

- `avg_sat`
- `avg_prior_ability`
- `avg_student_ses`
- `sat_participation_rate`
- `enrollment`
- `charter`
- `frpm_proxy`

## True Formula Sketch

Example:

```text
school_environment_ses ~ Normal(location_wealth, noise)
student_ses ~ Normal(school_environment_ses, student_noise)
prior_ability ~ 0.5 * student_ses + student_noise
tutoring ~ student_ses + motivation + noise
school_choice ~ student_ses + prior_ability + school_environment_ses
avg_student_ses ~ average student_ses of enrolled students
school_factors ~ school_quality + school_environment_ses + noise
sat_score ~ prior_ability + tutoring + school_factors + noise
```

The true school effect can be encoded as:

```text
school_effect = school_factors
```

We will know this true effect because we created it.

## Experiments

### Experiment 1: Naive Aggregate Model

Use only school-level aggregates:

```text
charter -> avg_sat
frpm_proxy -> charter
frpm_proxy -> avg_sat
enrollment -> charter
enrollment -> avg_sat
```

Expected result:

The estimate may be too small, wrong sign, or unstable because the graph ignores prior ability, family selection, school-origin mechanisms, and SAT participation selection.

Diagram:

```mermaid
flowchart LR
    frpm_proxy --> charter
    frpm_proxy --> avg_sat
    enrollment --> charter
    enrollment --> avg_sat
    charter --> avg_sat
```

### Experiment 2: Add Location

Use:

```text
location_wealth -> frpm_proxy
location_wealth -> charter
location_wealth -> school_factors_proxy
school_factors_proxy -> avg_sat
frpm_proxy -> avg_sat
charter -> avg_sat
```

Expected result:

Better than experiment 1, but still incomplete.

Diagram:

```mermaid
flowchart LR
    location_wealth --> frpm_proxy
    location_wealth --> charter
    location_wealth --> school_factors_proxy
    school_factors_proxy --> avg_sat
    frpm_proxy --> avg_sat
    charter --> avg_sat
```

### Experiment 3: Add Aggregated Student Background

Use school-level averages of variables that are usually hidden:

```text
avg_prior_ability -> avg_sat
avg_student_ses -> avg_sat
avg_student_ses -> charter
avg_student_ses -> school_factors_proxy
school_factors_proxy -> avg_sat
charter -> avg_sat
```

Expected result:

Estimate should move closer to the true effect, showing why missing student background matters.

Diagram:

```mermaid
flowchart LR
    avg_student_ses --> avg_prior_ability
    avg_student_ses --> charter
    avg_student_ses --> avg_sat
    avg_student_ses --> school_factors_proxy
    avg_prior_ability --> avg_sat
    school_factors_proxy --> avg_sat
    charter --> avg_sat
```

### Experiment 4: Student-Level Model

Use the synthetic student-level data:

```text
school_choice -> school
school -> school_factors
school_factors -> sat_score
prior_ability -> school_choice
prior_ability -> sat_score
student_ses -> prior_ability
student_ses -> tutoring
student_ses -> school_choice
tutoring -> sat_score
```

Expected result:

This should recover the school effect more credibly than the aggregate models.

Diagram:

```mermaid
flowchart LR
    student_ses --> prior_ability
    student_ses --> tutoring
    student_ses --> school_choice
    prior_ability --> school_choice
    prior_ability --> sat_score
    tutoring --> sat_score
    school_choice --> school
    school --> school_factors
    school_factors --> sat_score
```

## Graph Comparison

The diagrams should be compared as competing assumptions, not as decoration.

Important: an edge means "we assume a causal path exists." It does not mean the effect is large. A weak 1x path and a strong 10x path look the same in these diagrams, so effect size must be discussed separately in the simulation output.

### Hidden True Process: Individual Framing

This is the individual-student version. Group context affects school mechanisms, not the individual SAT score directly.

```mermaid
flowchart LR
    school_environment_ses --> school_choice
    school_environment_ses --> school_factors
    student_ses --> prior_ability
    student_ses --> tutoring
    student_ses --> school_choice
    prior_ability --> school_choice
    prior_ability --> sat_score
    motivation --> tutoring
    motivation --> sat_score
    tutoring --> sat_score
    school_choice --> school
    school --> school_factors
    school_factors --> sat_score
```

### Hidden True Process: Aggregate Framing

This is the school-average version. Now `avg_student_ses` is a population/composition metric and the target is `avg_sat`.

```mermaid
flowchart LR
    school_environment_ses --> avg_student_ses
    school_environment_ses --> school_factors
    avg_student_ses --> avg_prior_ability
    avg_student_ses --> avg_tutoring
    avg_student_ses --> sat_participation_rate
    school --> school_factors
    avg_prior_ability --> avg_sat
    avg_tutoring --> avg_sat
    sat_participation_rate --> avg_sat
    school_factors --> avg_sat
```

### Observed Aggregate Baseline

This is close to the meetup-style model. It is easy to estimate, but it leaves most of the hidden process outside the graph.

```mermaid
flowchart LR
    pct_frpm --> charter
    pct_frpm --> math_sat
    k12_enrollment --> charter
    k12_enrollment --> math_sat
    charter --> math_sat
```

### Aggregate Model With SAT Participation

This version makes selection into SAT taking visible. It is still aggregate, but it separates score from tested-population composition.

```mermaid
flowchart LR
    frpm_proxy --> charter
    frpm_proxy --> sat_participation_rate
    frpm_proxy --> avg_sat
    enrollment --> sat_participation_rate
    enrollment --> avg_sat
    charter --> sat_participation_rate
    charter --> avg_sat
    sat_participation_rate --> avg_sat
```

### Aggregate Model With Background Proxies

This is the strongest synthetic aggregate version if we allow normally hidden averages into the school-level table.

```mermaid
flowchart LR
    school_environment_ses --> avg_student_ses
    school_environment_ses --> charter
    school_environment_ses --> school_factors_proxy
    avg_student_ses --> avg_prior_ability
    avg_student_ses --> charter
    avg_student_ses --> avg_sat
    avg_student_ses --> school_factors_proxy
    avg_prior_ability --> avg_sat
    charter --> school_factors_proxy
    school_factors_proxy --> avg_sat
    charter --> avg_sat
```

### Student-Level Model

This version asks a better causal question because it keeps individual background and school exposure separate.

```mermaid
flowchart LR
    student_ses --> prior_ability
    student_ses --> tutoring
    student_ses --> school_choice
    prior_ability --> school_choice
    prior_ability --> sat_score
    motivation --> tutoring
    motivation --> sat_score
    tutoring --> sat_score
    school_choice --> school
    school --> school_factors
    school_factors --> sat_score
```

### What To Compare

For each graph, compare:

- what treatment it estimates
- what outcome it uses
- which backdoor paths it claims to close
- which hidden variables are still missing
- whether the estimate is close to the known synthetic ground truth

## What We Want To Demonstrate

The article should show:

1. A simple aggregate model can produce a small estimated school effect.
2. The small estimate can happen even when the true school effect exists.
3. Adding missing variables changes the estimate.
4. Student-level data supports better questions than aggregate school data.
5. DoWhy is useful for making assumptions explicit, not for proving broad claims automatically.

## Diagram Recommendation

For documentation:

```text
Use Mermaid.
```

Reasons:

- works directly in Markdown on GitHub-like renderers
- no JavaScript build step
- good enough for DAGs and article drafts
- easy to edit while discussing graph assumptions

For a future interactive article:

```text
Use React Flow with ELK layout, or Cytoscape.js if graph analysis matters.
```

React Flow is the best fit if we want an editable comparison UI where readers can drag nodes, toggle edges, and compare assumptions. ELK layout is a good companion because causal DAGs need stable layered layouts, not force-directed movement.

Cytoscape.js is the better fit if we want graph visualization plus graph algorithms, filtering, selection, and richer network-analysis behavior.

I would not start with D3 force layouts. Force-directed graphs look good for networks, but causal DAGs need readable direction and stable layout. For causal diagrams, a layered DAG layout is usually clearer than a physics simulation.

Recommendation:

```text
Start with Mermaid in Markdown.
Move to React Flow + ELK only if the article becomes interactive.
Use Cytoscape.js only if we need graph-analysis features, not just diagram comparison.
```

## Implementation Plan

Create a new script later:

```text
src/sat_causality_benchmark/synthetic_school.py
```

It should:

1. Generate student-level data.
2. Generate school-level data.
3. Aggregate to school-level data.
4. Run naive and richer DoWhy models.
5. Print true effect vs estimated effects.
6. Save optional JSONL outputs under `data/synthetic_school/`.

Keep the first version deterministic with a fixed random seed.

## Success Criteria

The synthetic example is useful if it can show:

- true school effect is nonzero by construction
- simple aggregate graph estimates a misleading small or wrong effect
- better graph/data moves estimate closer to truth
- the explanation is understandable without advanced statistics

If the simulation cannot produce that clearly, revise the data-generating process rather than forcing the conclusion.
