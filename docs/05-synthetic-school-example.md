# Synthetic School Example

This doc designs a synthetic dataset to demonstrate the main article idea:

```text
A simple aggregate causal graph can produce a misleading conclusion even when school quality truly affects students in the underlying process.
```

This is not meant to prove the California result is wrong. It is meant to prove that the reasoning pattern is unsafe.

## Why Synthetic Data

The current California dataset is aggregate. It does not contain:

- individual student prior ability
- individual family background
- teacher quality
- peer quality
- school resources
- student-level SAT participation decisions
- individual SAT scores

Synthetic data lets us create the hidden reality directly. Then we can aggregate it and test whether simplified graphs recover or miss the true effect.

That makes it ideal for an article about wrong graphs and overclaiming.

## Core Story

We create students assigned to schools.

Each student has:

- prior ability
- family resources
- motivation
- tutoring access

Each school has:

- teacher quality
- peer quality
- resources
- school culture
- average socioeconomic context

SAT score is generated from both student and school factors.

Then we aggregate to school averages and pretend we only have weak school-level data, similar to the California example.

## True Data-Generating Graph

The hidden true graph could be:

```mermaid
flowchart LR
    family_resources --> prior_ability
    family_resources --> tutoring
    family_resources --> school_choice
    prior_ability --> school_choice
    prior_ability --> sat_score
    motivation --> sat_score
    tutoring --> sat_score
    school_choice --> school
    school --> teacher_quality
    school --> peer_quality
    school --> school_resources
    teacher_quality --> sat_score
    peer_quality --> sat_score
    school_resources --> sat_score
```

Important: school truly matters in this world through:

- teacher quality
- peer quality
- school resources

But families also select into schools, so naive comparisons are confounded.

## Variables To Simulate

Student-level variables:

- `student_id`
- `school_id`
- `family_resources`
- `prior_ability`
- `motivation`
- `tutoring`
- `sat_takes_test`
- `sat_score`

School-level variables:

- `school_id`
- `school_quality`
- `teacher_quality`
- `peer_quality`
- `school_resources`
- `charter`
- `location_wealth`
- `enrollment`

Aggregated variables:

- `avg_sat`
- `avg_prior_ability`
- `avg_family_resources`
- `sat_participation_rate`
- `enrollment`
- `charter`
- `frpm_proxy`

## True Formula Sketch

Example:

```text
family_resources ~ Normal(location_wealth, noise)
prior_ability ~ 0.5 * family_resources + student_noise
tutoring ~ family_resources + motivation + noise
school_choice ~ family_resources + prior_ability + location_wealth
teacher_quality ~ school_quality + resources + noise
peer_quality ~ average prior ability of enrolled students
sat_score ~ prior_ability + tutoring + teacher_quality + peer_quality + resources + noise
```

The true school effect can be encoded as:

```text
school_effect = teacher_quality + peer_quality + school_resources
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

The estimate may be too small, wrong sign, or unstable because the graph ignores prior ability, family selection, teacher quality, peer quality, and SAT participation selection.

### Experiment 2: Add Location

Use:

```text
location_wealth -> frpm_proxy
location_wealth -> charter
location_wealth -> avg_sat
frpm_proxy -> avg_sat
charter -> avg_sat
```

Expected result:

Better than experiment 1, but still incomplete.

### Experiment 3: Add Aggregated Student Background

Use school-level averages of variables that are usually hidden:

```text
avg_prior_ability -> avg_sat
avg_family_resources -> avg_sat
avg_family_resources -> charter
charter -> avg_sat
```

Expected result:

Estimate should move closer to the true effect, showing why missing student background matters.

### Experiment 4: Student-Level Model

Use the synthetic student-level data:

```text
school_quality -> sat_score
prior_ability -> school_quality
prior_ability -> sat_score
family_resources -> school_quality
family_resources -> sat_score
tutoring -> sat_score
```

Expected result:

This should recover the school effect more credibly than the aggregate models.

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
Use Cytoscape.js or React Flow.
```

Cytoscape.js is strong for graph visualization and layouts. React Flow is strong if we want an editable UI where readers can drag nodes and change edges.

I would not start with D3 force layouts. Force-directed graphs look good for networks, but causal DAGs need readable direction and stable layout. For causal diagrams, a layered DAG layout is usually clearer than a physics simulation.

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
6. Save optional JSONL outputs under `synthetic_school/`.

Keep the first version deterministic with a fixed random seed.

## Success Criteria

The synthetic example is useful if it can show:

- true school effect is nonzero by construction
- simple aggregate graph estimates a misleading small or wrong effect
- better graph/data moves estimate closer to truth
- the explanation is understandable without advanced statistics

If the simulation cannot produce that clearly, revise the data-generating process rather than forcing the conclusion.
