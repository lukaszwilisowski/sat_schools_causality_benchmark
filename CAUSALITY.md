# Causality Rules Of Thumb

This note is a practical checklist for reading and running causal analyses in this repo. The main point:

```text
Correlation is a diagnostic, not a gatekeeper.
DoWhy is an assumption-checking and estimation tool, not a proof machine.
A causal estimate is only as credible as the graph, data, measurement, timing, and identification strategy behind it.
```

The diagrams use Mermaid, the same Markdown diagram format used in `docs/05-synthetic-school-example.md`.

## Short Workflow

1. Start with descriptive checks.

Look at group sizes, missingness, distributions, outliers, raw means, and simple correlations.

```mermaid
flowchart LR
    data[data] --> checks[descriptive checks]
    checks --> association[raw association]
```

2. Define the causal question.

Be explicit about treatment, outcome, population, timing, and the intervention you imagine.

```mermaid
flowchart LR
    treatment[treatment] --> outcome[outcome]
    population[population] --> question[causal question]
    timing[timing] --> question
    treatment --> question
    outcome --> question
```

3. Draw the graph before trusting the estimate.

The graph states what causes what, what confounds what, what is downstream, and what is missing.

```mermaid
flowchart LR
    confounder[confounder] --> treatment[treatment]
    confounder --> outcome[outcome]
    treatment --> outcome
```

4. Estimate under stated assumptions.

DoWhy can identify and estimate an effect if the graph and data support it.

```mermaid
flowchart LR
    graph[causal graph] --> identification[identification]
    identification --> estimator[estimator]
    estimator --> estimate[effect estimate]
```

5. Refute and stress-test.

Refuters and sensitivity checks can catch some fragile estimates. They do not validate the whole graph.

```mermaid
flowchart LR
    estimate[effect estimate] --> refuters[refuters]
    refuters --> robust[less fragile]
    refuters --> fragile[more fragile]
```

6. Interpret narrowly.

Say what was estimated, under which graph, with which variables, in which population.

```mermaid
flowchart LR
    estimate[estimate] --> assumptions[assumptions]
    assumptions --> conclusion[narrow conclusion]
```

## What DoWhy Can And Cannot Prove

DoWhy can help with:

- making assumptions explicit as a graph
- checking whether the effect is identifiable under that graph
- estimating the effect with a chosen method
- running refutation and sensitivity diagnostics

DoWhy cannot prove broad real-world causality by itself.

The safe interpretation is:

```text
If the graph is correct, the variables measure what we think they measure, the timing is right,
the data are good enough, and the estimator assumptions hold, then this is the estimated causal
effect under those assumptions.
```

```mermaid
flowchart LR
    assumptions[assumptions] --> dowhy[DoWhy]
    data[data] --> dowhy
    dowhy --> estimate[estimated effect]
    estimate --> narrow[narrow claim under assumptions]
```

Avoid:

```text
DoWhy proved X causes Y.
DoWhy proved X does not cause Y.
```

Prefer:

```text
Under this graph and dataset, the estimated effect of X on Y is ...
```

## Correlation First?

Usually yes, measure raw association first. It is a useful sanity check.

But do not use correlation as a hard gatekeeper.

```mermaid
flowchart LR
    X[X] --> Y[Y]
    hidden[hidden structure] --> association[observed correlation]
    X --> association
    Y --> association
```

If correlation is present:

- it may be causal
- it may be confounded
- it may be selection bias
- it may be reverse causality
- it may be a proxy relationship

If correlation is absent:

- a large simple average effect is less likely
- but causality can still exist and be hidden

Reasons no visible correlation can still hide causality:

- positive and negative subgroup effects cancel out
- the relationship is nonlinear
- measurement is noisy
- treatment timing is wrong
- the wrong outcome is measured
- the effect exists only for some groups
- selection bias masks the effect
- a collider or mediator was controlled for

```mermaid
flowchart LR
    treatment[treatment] --> low_ses[low SES effect +20]
    treatment --> high_ses[high SES effect -20]
    low_ses --> avg[average effect near 0]
    high_ses --> avg
```

Practical rule:

```text
No correlation means: be skeptical, inspect the design, and ask whether the target effect could be heterogeneous, nonlinear, selected, delayed, or badly measured.
It does not automatically mean: no causality.
```

## Causal Vocabulary

### Association / Correlation

Two variables move together in observed data.

This does not say why.

```mermaid
flowchart LR
    X[X] --- Y[Y]
```

Correct reading:

```text
X and Y are statistically related.
```

Incorrect reading:

```text
X causes Y.
```

### Causation

Changing X would change Y, holding the relevant background conditions fixed.

```mermaid
flowchart LR
    X[X] --> Y[Y]
```

Correct reading:

```text
An intervention on X changes Y.
```

### Treatment

The variable or action whose effect we want to estimate.

In the school example, `charter` is the treatment in the meetup-style model. It is not the same as "school quality."

```mermaid
flowchart LR
    treatment[charter] --> outcome[math SAT]
```

### Outcome

The result variable we care about.

In the school example, `math_sat` is a school average among SAT test takers, not an individual student's score.

```mermaid
flowchart LR
    treatment[treatment] --> outcome[outcome]
```

### Unit

The thing one row represents: a student, school, district, customer, account, day, etc.

Changing the unit changes the question.

```mermaid
flowchart LR
    student[student row] --> student_question[individual effect]
    school[school row] --> school_question[aggregate effect]
```

### Population

The group the estimate is meant to describe.

An effect estimated on California schools with SAT data may not generalize to all schools, all students, or another country.

```mermaid
flowchart LR
    sample[sample] --> estimate[estimate]
    population[target population] -. generalize? .-> estimate
```

### Estimand

The exact causal quantity you want.

Example:

```text
Average effect of charter status on school-average SAT math score among California schools with reported SAT data.
```

```mermaid
flowchart LR
    question[causal question] --> estimand[estimand]
    estimand --> target[target quantity]
```

### Estimate

The number produced by the analysis.

The estimand is the target. The estimate is the measured approximation.

```mermaid
flowchart LR
    estimand[target causal quantity] --> estimator[method]
    data[data] --> estimator
    estimator --> estimate[number]
```

### Estimator

The method used to produce the estimate: regression, matching, weighting, instrumental variables, difference-in-differences, etc.

```mermaid
flowchart LR
    data[data] --> estimator[estimator]
    graph[graph assumptions] --> estimator
    estimator --> estimate[estimate]
```

### Causal Graph / DAG

A graph of assumed causal relationships. DAG means directed acyclic graph: arrows have direction and no directed loop.

```mermaid
flowchart LR
    A[A] --> B[B]
    B --> C[C]
    A --> C
```

The graph is an assumption, not a discovery by itself.

### Node

A variable in the graph.

```mermaid
flowchart LR
    X[X is a node]
```

### Edge / Arrow

An assumed direct causal path from one node to another.

```mermaid
flowchart LR
    cause[cause] --> effect[effect]
```

An arrow does not say the effect is large. It only says the path exists in the assumed graph.

### Confounder

A variable that affects both treatment and outcome.

If not handled, it can make treatment look causal even when it is not.

```mermaid
flowchart LR
    confounder[pct_frpm] --> treatment[charter]
    confounder --> outcome[math SAT]
    treatment --> outcome
```

### Backdoor Path

A non-causal path from treatment to outcome through a common cause.

```mermaid
flowchart LR
    treatment[charter] <-- confounder[pct_frpm] --> outcome[math SAT]
```

The path `charter <- pct_frpm -> math_sat` is a backdoor path.

### Adjustment / Control

Including variables to block confounding paths.

```mermaid
flowchart LR
    confounder[pct_frpm adjusted] --> treatment[charter]
    confounder --> outcome[math SAT]
    treatment --> outcome
```

Controls are not automatically good. Controlling for the wrong variable can create bias.

### Bad Control

A variable that should not be adjusted for because it is downstream of treatment, a collider, or otherwise changes the estimand.

```mermaid
flowchart LR
    treatment[charter] --> bad_control[enrollment after school choice]
    bad_control --> outcome[math SAT]
```

If `enrollment` is partly caused by `charter`, controlling for it can block part of the treatment effect.

### Mediator

A variable on the causal path from treatment to outcome.

```mermaid
flowchart LR
    treatment[charter] --> mediator[test taker rate]
    mediator --> outcome[math SAT]
```

Controlling for a mediator estimates a more direct effect, not the total effect.

### Collider

A variable caused by two other variables.

Controlling for a collider can create a false association.

```mermaid
flowchart LR
    treatment[charter] --> collider[selected into SAT sample]
    hidden[unobserved motivation] --> collider
    hidden --> outcome[math SAT]
```

If you condition on `selected into SAT sample`, treatment and hidden motivation can become associated.

### Selection Bias

Bias caused by which rows enter the dataset or which outcomes are observed.

In SAT data, scores are only observed among SAT takers and are suppressed for small tester counts.

```mermaid
flowchart LR
    treatment[school context] --> selected[SAT taker / reported score]
    ability[student ability] --> selected
    ability --> outcome[SAT score]
```

### Omitted Variable

A relevant variable missing from the model.

```mermaid
flowchart LR
    omitted[prior ability] --> treatment[school choice]
    omitted --> outcome[SAT score]
    treatment --> outcome
```

Missing omitted variables can make an estimate too large, too small, zero, or wrong-signed.

### Unobserved Confounding

Confounding from a variable you do not observe.

```mermaid
flowchart LR
    U[unobserved family resources] --> treatment[school choice]
    U --> outcome[SAT score]
    treatment --> outcome
```

DoWhy cannot adjust for a confounder that is missing from the data unless the design has another identification strategy.

### Proxy

A measured variable used as an imperfect stand-in for something else.

Example: `pct_frpm` is a rough proxy for socioeconomic composition. It is not full family background.

```mermaid
flowchart LR
    true_ses[true SES] --> proxy[pct_frpm]
    true_ses --> outcome[SAT score]
```

Proxies can help, but they do not solve the missing-variable problem completely.

### Measurement Error

The observed variable is noisy or mismeasured.

```mermaid
flowchart LR
    true_value[true school factor] --> observed[observed proxy]
    noise[measurement noise] --> observed
```

Measurement error can weaken or distort estimates.

### Reverse Causality

The apparent cause may actually be caused by the outcome or by earlier versions of the outcome.

```mermaid
flowchart LR
    prior_scores[prior SAT reputation] --> school_choice[school choice]
    school_choice --> current_scores[current SAT score]
```

Timing matters. Cause must come before effect.

### Counterfactual

What would have happened to the same unit under a different treatment.

```mermaid
flowchart LR
    same_student[same student] --> factual[attends school A]
    same_student -. impossible to observe together .-> counterfactual[attends school B]
```

Causal inference is hard because we never observe both worlds for the same unit at the same time.

### Intervention

A deliberate change to treatment, written as `do(X = x)` in causal notation.

```mermaid
flowchart LR
    intervention[do charter = 1] --> outcome[math SAT]
    confounder[pct_frpm] --> outcome
```

Intervention is different from passively observing that `X = x`.

### Identification

Showing that the causal estimand can be computed from the observed data under the graph assumptions.

```mermaid
flowchart LR
    graph[graph] --> identification[identification]
    data[observed data] --> identification
    identification --> estimable[effect can be estimated]
```

If an effect is not identifiable, a bigger regression does not fix the causal question.

### Backdoor Adjustment

A strategy that controls for sufficient confounders to block backdoor paths.

```mermaid
flowchart LR
    confounder[Z] --> treatment[X]
    confounder --> outcome[Y]
    treatment --> outcome
```

Adjustment set:

```text
control for Z
```

### Frontdoor Strategy

A strategy that uses a mediator-like observed mechanism when unobserved confounding affects treatment and outcome.

```mermaid
flowchart LR
    U[unobserved confounder] --> X[treatment]
    U --> Y[outcome]
    X --> M[mediator]
    M --> Y
```

Frontdoor identification needs strong assumptions. Do not assume it applies just because a mediator exists.

### Instrumental Variable

A variable that affects treatment, affects outcome only through treatment, and is not confounded with the outcome.

```mermaid
flowchart LR
    instrument[lottery offer] --> treatment[school attended]
    treatment --> outcome[SAT score]
    U[unobserved background] --> treatment
    U --> outcome
```

A valid instrument is powerful but hard to defend.

### Randomized Experiment

Treatment is assigned randomly, so treatment is independent of pre-treatment confounders in expectation.

```mermaid
flowchart LR
    random[random assignment] --> treatment[treatment]
    treatment --> outcome[outcome]
    confounders[background factors] --> outcome
```

Randomization is usually stronger causal evidence than observational adjustment.

### Observational Study

Treatment is not randomly assigned. The analyst must model or design around confounding.

```mermaid
flowchart LR
    confounder[background] --> treatment[treatment]
    confounder --> outcome[outcome]
    treatment --> outcome
```

Most business and education datasets are observational.

### Average Treatment Effect / ATE

The average effect across a population.

```mermaid
flowchart LR
    person1[effect +20] --> average[ATE]
    person2[effect 0] --> average
    person3[effect -5] --> average
```

ATE can be near zero even when some subgroups have real effects.

### Conditional Average Treatment Effect / CATE

The average effect within a subgroup or condition.

```mermaid
flowchart LR
    treatment[treatment] --> low_ses[effect for low SES]
    treatment --> high_ses[effect for high SES]
```

Useful when effects are heterogeneous.

### Individual Treatment Effect / ITE

The effect for one unit.

```mermaid
flowchart LR
    student[one student] --> effect[effect for that student]
```

ITE is usually much harder to estimate than ATE.

### Heterogeneous Effects

The treatment effect differs across groups or units.

```mermaid
flowchart LR
    treatment[treatment] --> group_a[group A effect +]
    treatment --> group_b[group B effect 0]
    treatment --> group_c[group C effect -]
```

Heterogeneity is one reason an average effect can be misleading.

### Positivity / Overlap

For each relevant type of unit, there must be some treated and some untreated examples.

```mermaid
flowchart LR
    subgroup[subgroup] --> treated[treated exists]
    subgroup --> untreated[untreated exists]
```

If all high-poverty schools are one treatment type and all low-poverty schools are another, the comparison is weak.

### SUTVA / Interference

SUTVA assumes one unit's treatment does not affect another unit's outcome and that treatment is well-defined.

```mermaid
flowchart LR
    student_a[student A school] -. peer spillover .-> student_b[student B score]
```

Schools often violate no-interference assumptions because peers affect each other.

### Ecological Fallacy / Aggregation Bias

A relationship at the group level may not hold at the individual level.

```mermaid
flowchart LR
    school_avg[school average SAT] --> aggregate_claim[aggregate claim]
    student_score[individual SAT] --> individual_question[individual claim]
```

School-average data cannot directly answer what would happen to a particular student.

### Statistical Significance

A measure of whether an estimate is unlikely under a null model, given assumptions.

```mermaid
flowchart LR
    estimate[estimate] --> pvalue[p-value]
    sample_size[sample size] --> pvalue
    noise[noise] --> pvalue
```

Statistical significance is not the same as causal validity or practical importance.

### Practical Significance

Whether the effect size matters in the real world.

```mermaid
flowchart LR
    effect_size[effect size] --> decision[decision relevance]
    cost[cost / risk] --> decision
```

A tiny precisely estimated effect may not matter.

### Refuter

A diagnostic that perturbs the setup to test estimate fragility.

```mermaid
flowchart LR
    estimate[original estimate] --> placebo[placebo treatment]
    estimate --> subset[data subset]
    estimate --> random_cause[random common cause]
```

Passing refuters does not prove the graph is correct.

### Sensitivity Analysis

Analysis of how much conclusions change when assumptions change.

```mermaid
flowchart LR
    assumption_a[assumption A] --> estimate1[estimate 1]
    assumption_b[assumption B] --> estimate2[estimate 2]
    assumption_c[assumption C] --> estimate3[estimate 3]
```

If the estimate moves a lot, the conclusion should be cautious.

### Causal Discovery

Trying to learn graph structure from data.

```mermaid
flowchart LR
    data[data] --> algorithm[discovery algorithm]
    algorithm --> proposed_graph[proposed graph]
```

Causal discovery can suggest graphs, but it does not remove the need for domain assumptions.

### Data-Generating Process / DGP

The real process that produced the data.

```mermaid
flowchart LR
    DGP[true process] --> observed_data[observed data]
    observed_data --> model[model]
```

In synthetic data, we know the DGP. In real data, we only approximate it.

## School/SAT Example Translation

The narrow defensible claim:

```text
Under this aggregate graph and proxy set, the adjusted relationship between charter status and school-average SAT outcomes is small or unstable.
```

```mermaid
flowchart LR
    pct_frpm[pct_frpm] --> charter[charter]
    pct_frpm --> math_sat[school-average math SAT]
    participation[SAT participation] --> math_sat
    context[county / environment] --> pct_frpm
    context --> charter
    charter --> math_sat
```

The overclaim to avoid:

```text
School does not affect SAT results.
```

Why it is wrong:

```mermaid
flowchart LR
    prior_ability[prior ability missing] --> sat_score[individual SAT score]
    family[family background missing] --> sat_score
    tutoring[tutoring missing] --> sat_score
    school_factors[school factors mostly missing] --> sat_score
    sat_score --> school_average[school average among SAT takers]
```

## Final Heuristic

Use this decision rule:

```text
1. Correlation present?
   Good. Ask whether it is causal, confounded, selected, or reverse.

2. Correlation absent?
   Be skeptical of a large simple average effect, but check for heterogeneity, nonlinearity, bad timing, selection, and measurement error.

3. DoWhy finds an effect?
   Treat it as evidence under the graph, not final proof.

4. DoWhy does not find an effect?
   Treat it as failure to find an effect under that graph, not proof of no causality.

5. Result changes under plausible graphs?
   The conclusion should be about fragility and assumptions, not a broad real-world claim.
```

```mermaid
flowchart TD
    association[check association] --> graph[draw graph]
    graph --> identify[identify estimand]
    identify --> estimate[estimate effect]
    estimate --> refute[refute / sensitivity]
    refute --> narrow[make narrow claim]
    narrow --> missing[state missing variables]
```
