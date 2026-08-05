# Causality Rules Of Thumb

This note explains the causal vocabulary used in this repository, using the California school/SAT example throughout.

The main idea:

```text
Correlation is a diagnostic, not a gatekeeper.
DoWhy is an assumption-checking and estimation tool, not a proof machine.
A causal estimate is only as credible as the graph, data, measurement, timing, and identification strategy behind it.
```

The diagrams use Mermaid, the same Markdown diagram format used in `docs/05-synthetic-school-example.md`.

## School Terms First

These terms are easy to misread if you are not used to the US school system or the California dataset.

### SAT

SAT is a standardized test used for US college admissions.

In this dataset, SAT scores are not individual student records. They are school-level averages among students who took the SAT.

```mermaid
flowchart LR
    students[students who took SAT] --> average[school average SAT score]
```

Important:

```text
school average SAT score != every student's SAT score
school average SAT score != school quality
```

### SAT Math Score

`math_sat` means the school's average SAT math score.

It is an average over SAT test takers at that school.

```mermaid
flowchart LR
    student_scores[individual math scores] --> math_sat[school average math SAT]
```

### SAT Total Score

`sat_total` means:

```text
reading SAT average + math SAT average + writing SAT average
```

It is still a school average, not an individual score.

```mermaid
flowchart LR
    reading[reading average] --> total[sat_total]
    math[math average] --> total
    writing[writing average] --> total
```

### GE1500 Share

`ge1500_share` means the share of SAT test takers at a school who scored at least 1500 combined points.

```mermaid
flowchart LR
    high_scorers[test takers with score >= 1500] --> share[ge1500_share]
    all_takers[all SAT test takers] --> share
```

It is a share among test takers, not among all students.

### SAT Test Takers

`sat_test_takers` means the number of students at a school who took the SAT.

This matters because SAT taking is optional or selective in many contexts.

```mermaid
flowchart LR
    all_students[all grade 12 students] --> takers[SAT test takers]
    takers --> score_average[reported SAT average]
```

### Grade 12

Grade 12 is the final year of US high school, usually age 17 to 18.

```mermaid
flowchart LR
    grade9[grade 9] --> grade10[grade 10]
    grade10 --> grade11[grade 11]
    grade11 --> grade12[grade 12]
```

### Test Taker Rate

`test_taker_rate` means:

```text
SAT test takers / grade 12 enrollment
```

Example:

```text
100 SAT test takers / 200 grade 12 students = 0.50
```

```mermaid
flowchart LR
    takers[SAT test takers] --> rate[test_taker_rate]
    grade12[grade 12 enrollment] --> rate
```

This is important because two schools with the same true student ability can have different average SAT scores if different types of students choose to take the SAT.

### K-12

K-12 means kindergarten through grade 12.

It covers the full US school path from early school through the final high-school grade.

```mermaid
flowchart LR
    K[kindergarten] --> grades[grades 1-11]
    grades --> G12[grade 12]
```

### K-12 Enrollment

`k12_enrollment` means total enrollment from kindergarten through grade 12.

In this repo, it is used as a rough school-size variable.

```mermaid
flowchart LR
    elementary[younger grades] --> enrollment[k12_enrollment]
    highschool[high school grades] --> enrollment
```

It is not the same as grade 12 enrollment.

### Charter School

A charter school is a publicly funded school that usually has more operational independence than a regular public school.

In this dataset, `charter` is a yes/no school attribute.

```mermaid
flowchart LR
    school[school] --> charter[charter yes/no]
```

Do not read `charter` as:

```text
better school
private school
school quality
all school differences
```

It is only one school category.

### FRPM

FRPM means free or reduced-price meals.

`pct_frpm` means the share of students eligible for free or reduced-price meals. It is often used as a rough poverty or socioeconomic proxy.

```mermaid
flowchart LR
    family_resources[family resources] --> pct_frpm[pct_frpm proxy]
    pct_frpm --> school_context[school composition]
```

It is useful, but crude. It does not directly measure:

- parental education
- tutoring
- home learning environment
- prior student ability
- motivation
- neighborhood safety
- peer group quality

### School, District, County

A school belongs to a district. A district belongs to a county.

```mermaid
flowchart LR
    school[school] --> district[district]
    district --> county[county]
```

These are geography and administration variables. They can proxy local context, but they are not direct measures of student ability or school quality.

### CDS Code

`CDSCode` is a California school identifier used to join files.

In this repo, SAT `cds` must be left-padded to 14 characters before joining to `schools.CDSCode` and `frpm.CDSCode`.

```mermaid
flowchart LR
    satscores[satscores cds] --> normalized[14 character CDSCode]
    normalized --> schools[schools table]
    normalized --> frpm[frpm table]
```

### Magnet

`Magnet` indicates whether a school has a magnet program.

A magnet school or program usually has a special theme or focus, such as science, arts, or technology.

```mermaid
flowchart LR
    school[school] --> magnet[magnet yes/no]
```

It is a weak school-factor proxy, not a complete measure of school quality.

### Virtual

`Virtual` describes whether the school has virtual or online operation in the directory data.

```mermaid
flowchart LR
    school[school] --> virtual[virtual status]
```

In the experiments, `virtual_p` and `virtual_f` are simple indicators derived from this field.

### Nontraditional School

`nontraditional` is derived from `EdOpsName`.

It means the school's educational operation type is not listed as "Traditional."

```mermaid
flowchart LR
    EdOpsName[educational operation type] --> nontraditional[nontraditional yes/no]
```

It can capture some directory-level school differences, but it does not tell us teacher quality, curriculum strength, or student support quality.

### Funding Type

`FundingType` describes charter funding status in the directory data.

In the experiments, `direct_funded_charter` is one simple indicator from this field.

```mermaid
flowchart LR
    school[school] --> funding[funding type]
```

It is a school-directory proxy, not a causal mechanism by itself.

### School-Factor Proxy Block

The school-factor proxy block is a group of weak observed variables:

- magnet status
- nontraditional status
- K-12 vs high-school-only structure
- virtual status
- direct charter funding
- log enrollment

```mermaid
flowchart LR
    magnet[magnet] --> proxy_block[school-factor proxy block]
    nontraditional[nontraditional] --> proxy_block
    virtual[virtual status] --> proxy_block
    funding[funding type] --> proxy_block
    enrollment[log enrollment] --> proxy_block
```

This block is not true school quality. It only checks whether some observed directory differences absorb part of the simple charter estimate.

### School Quality

School quality is not directly observed in this dataset.

It could include:

- teaching quality
- curriculum
- peer environment
- counseling
- safety
- leadership
- course access
- test preparation
- attendance culture

```mermaid
flowchart LR
    teaching[teaching quality] --> school_quality[school quality not directly observed]
    curriculum[curriculum] --> school_quality
    peers[peer environment] --> school_quality
    counseling[counseling] --> school_quality
```

This is one reason the dataset cannot answer the broad parent question, "Would this school help my child?"

## The Main School Question

The meetup-style model asks a narrow question:

```text
Across schools, is charter status associated with average SAT math score after adjusting for a few observed school-level variables?
```

```mermaid
flowchart LR
    pct_frpm[pct_frpm] --> charter[charter]
    pct_frpm --> math_sat[school average math SAT]
    enrollment[k12 enrollment] --> charter
    enrollment --> math_sat
    charter --> math_sat
```

It does not answer the broader parent question:

```text
Would my child do better at school A than school B?
```

```mermaid
flowchart LR
    child[one child] --> school_A[school A]
    child -. counterfactual .-> school_B[school B]
    school_A --> outcome_A[possible SAT outcome]
    school_B --> outcome_B[unobserved alternative outcome]
```

These are different questions.

## Short Workflow

1. Start with descriptive checks.

Look at group sizes, missingness, distributions, raw means, and simple correlations.

```mermaid
flowchart LR
    school_data[school data] --> checks[descriptive checks]
    checks --> association[raw charter/SAT association]
```

2. Define the causal question.

Be explicit about treatment, outcome, population, timing, and the intervention you imagine.

```mermaid
flowchart LR
    treatment[charter status] --> question[causal question]
    outcome[school average SAT math] --> question
    population[California schools with SAT data] --> question
    timing[cross-sectional data] --> question
```

3. Draw the graph before trusting the estimate.

The graph states what causes what, what confounds what, what is downstream, and what is missing.

```mermaid
flowchart LR
    pct_frpm[pct_frpm] --> charter[charter]
    pct_frpm --> math_sat[math SAT]
    charter --> math_sat
```

4. Estimate under stated assumptions.

DoWhy can identify and estimate an effect if the graph and data support it.

```mermaid
flowchart LR
    graph_node[causal graph] --> identification[identification]
    identification --> estimator[estimator]
    estimator --> estimate[effect estimate]
```

5. Refute and stress-test.

Refuters and sensitivity checks can catch some fragile estimates. They do not validate the whole graph.

```mermaid
flowchart LR
    estimate[charter estimate] --> refuters[refuters]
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
    assumptions[school graph assumptions] --> dowhy[DoWhy]
    data[California aggregate school data] --> dowhy
    dowhy --> estimate[estimated charter effect]
    estimate --> narrow[narrow claim under assumptions]
```

Avoid:

```text
DoWhy proved school affects SAT.
DoWhy proved school does not affect SAT.
```

Prefer:

```text
Under this graph and dataset, the estimated effect of charter status on school-average SAT math is ...
```

## Correlation First?

Usually yes, measure raw association first. It is a useful sanity check.

But do not use correlation as a hard gatekeeper.

```mermaid
flowchart LR
    charter[charter] --> observed[observed charter/SAT association]
    math_sat[math SAT] --> observed
    hidden[hidden student and school context] --> observed
```

If correlation is present:

- it may be causal
- it may be confounded
- it may reflect selection into SAT taking
- it may be a proxy relationship
- it may be driven by geography or student composition

If correlation is absent:

- a large simple average effect is less likely
- but causality can still exist and be hidden

Reasons no visible correlation can still hide causality:

- positive and negative subgroup effects cancel out
- the relationship is nonlinear
- SAT participation selection masks the effect
- the wrong outcome is measured
- the effect exists only for some students
- student-level data are aggregated to school averages
- important variables are missing

```mermaid
flowchart LR
    school_factors[school factors] --> low_ses[effect for one group +20]
    school_factors --> high_ses[effect for another group -20]
    low_ses --> avg[average effect near 0]
    high_ses --> avg
```

Practical rule:

```text
No correlation means: be skeptical, inspect the design, and ask whether the target effect could be heterogeneous, nonlinear, selected, delayed, aggregated away, or badly measured.
It does not automatically mean: no causality.
```

## Adjustment And Control In The School Example

The ideal causal test would be:

```text
Take the same student.
Keep everything about the student and context unchanged.
Change only the school.
Observe the SAT result.
```

That is a real intervention. In real life, we cannot usually do it.

```mermaid
flowchart LR
    same_student[same student and context] --> school_A[attends school A]
    same_student -. impossible same-time alternative .-> school_B[attends school B]
    school_A --> SAT_A[SAT outcome A]
    school_B --> SAT_B[counterfactual SAT outcome B]
```

In observational school data, many things differ at the same time:

- family background
- prior ability
- school location
- poverty context
- school size
- peer group
- SAT participation
- curriculum
- teacher quality

Statistical adjustment is the approximation:

```text
Compare schools that are similar on selected variables, so those variables do not explain the charter/SAT difference.
```

```mermaid
flowchart LR
    school_data[observed school data] --> similar[compare similar schools]
    pct_frpm[pct_frpm] --> similar
    enrollment[enrollment] --> similar
    county[county context] --> similar
    similar --> adjusted[adjusted charter estimate]
```

So:

```text
Real control:
Actually keep a variable fixed.

Statistical control / adjustment:
Compare or model schools so the variable is similar across groups.
```

### Adjustment Example: FRPM

Raw comparison:

```text
Compare all charter schools with all non-charter schools.
```

Problem:

```text
The two groups may serve different student populations.
```

FRPM adjustment:

```text
Compare charter and non-charter schools with similar FRPM levels.
```

```mermaid
flowchart LR
    pct_frpm[pct_frpm] --> charter[charter]
    pct_frpm --> math_sat[math SAT]
    charter --> math_sat
```

Plain English:

```text
If poverty context affects both charter status and SAT scores, then adjusting for pct_frpm tries to avoid blaming charter status for differences that are really about student composition.
```

### Adjustment Example: Enrollment

Raw comparison may mix small schools and large schools.

Enrollment adjustment compares charter and non-charter schools with similar school size.

```mermaid
flowchart LR
    enrollment[k12 enrollment] --> charter[charter]
    enrollment --> math_sat[math SAT]
    charter --> math_sat
```

But this can be tricky. If charter status partly affects enrollment, then enrollment is not only a confounder. It may be downstream of charter status.

```mermaid
flowchart LR
    charter[charter] --> enrollment[k12 enrollment]
    enrollment --> math_sat[math SAT]
```

Then controlling for enrollment may block part of the charter effect.

### Adjustment Example: SAT Participation

SAT averages depend on who takes the SAT.

```mermaid
flowchart LR
    charter[charter] --> participation[test taker rate]
    pct_frpm[pct_frpm] --> participation
    participation --> math_sat[school average math SAT]
```

Controlling for `test_taker_rate` may answer:

```text
Among schools with similar SAT participation, what is the charter/SAT relationship?
```

But it may not answer:

```text
What is the total effect of charter status, including possible changes in who takes the SAT?
```

This is why the graph matters.

### Practical Implementations Of Adjustment

Adjustment can be implemented in several ways.

#### Stratification / Slicing

Compare charter and non-charter schools inside buckets.

```text
low FRPM schools:
  compare charter vs non-charter

medium FRPM schools:
  compare charter vs non-charter

high FRPM schools:
  compare charter vs non-charter
```

```mermaid
flowchart LR
    frpm_bucket[FRPM bucket] --> compare[compare charter vs non-charter inside bucket]
    compare --> adjusted[adjusted comparison]
```

Good because it is easy to inspect. Weakness: too many buckets can leave too little data.

#### Regression Adjustment

Include controls as model inputs.

```text
math_sat ~ charter + pct_frpm + k12_enrollment
```

The `charter` coefficient is interpreted as:

```text
Estimated charter difference after accounting for pct_frpm and k12_enrollment.
```

```mermaid
flowchart LR
    charter[charter] --> model[regression model]
    pct_frpm[pct_frpm] --> model
    enrollment[k12 enrollment] --> model
    model --> coefficient[charter coefficient]
```

Weakness: the model form can be wrong, and the controls may be the wrong controls.

#### Matching

For each charter school, find similar non-charter schools.

```text
Charter school:
  pct_frpm = 0.60
  enrollment = 1200
  county = Alameda

Matched non-charter school:
  pct_frpm = 0.58
  enrollment = 1300
  county = Alameda
```

```mermaid
flowchart LR
    charter_school[charter school] --> match[matched comparison]
    noncharter_school[similar non-charter school] --> match
    match --> difference[SAT difference]
```

Weakness: matching is hard when no similar comparison schools exist.

#### Weighting

Reweight schools so charter and non-charter groups look similar on controls.

```mermaid
flowchart LR
    raw[raw groups differ] --> weights[apply weights]
    weights --> balanced[balanced charter and non-charter groups]
    balanced --> estimate[weighted estimate]
```

Weakness: extreme weights can make estimates unstable.

#### Fixed Effects

Compare schools within the same county or district.

```text
math_sat ~ charter + pct_frpm + county_fixed_effects
```

```mermaid
flowchart LR
    county[county identity] --> fixed[county fixed effect]
    charter[charter] --> estimate[within-county estimate]
    pct_frpm[pct_frpm] --> estimate
    fixed --> estimate
```

This removes stable county-level differences. It does not remove hidden differences within the same county.

### What To Control For

Control for variables that plausibly cause both treatment and outcome.

```mermaid
flowchart LR
    pct_frpm[pct_frpm] --> charter[charter]
    pct_frpm --> math_sat[math SAT]
    charter --> math_sat
```

Be careful controlling for variables caused by the treatment.

```mermaid
flowchart LR
    charter[charter] --> test_taker_rate[test taker rate]
    test_taker_rate --> math_sat[math SAT]
```

Do not control for selection variables without a very explicit reason.

```mermaid
flowchart LR
    charter[charter] --> selected[has reported SAT score]
    ability[student ability] --> selected
    ability --> math_sat[math SAT]
```

Plain rule:

```text
Adjustment is simulated isolation, not real isolation.
It reduces specific known confounding.
It does not guarantee causality unless the adjustment set is correct.
```

## Causal Vocabulary

### Association / Correlation

Two variables move together in observed data.

This does not say why.

```mermaid
flowchart LR
    charter[charter] --- math_sat[math SAT]
```

Correct reading:

```text
Charter status and math SAT are statistically related.
```

Incorrect reading:

```text
Charter status causes math SAT differences.
```

### Causation

Changing one thing would change another thing.

```mermaid
flowchart LR
    school_factors[school factors] --> sat_score[SAT score]
```

Correct reading:

```text
An intervention on school factors changes SAT outcomes.
```

### Treatment

The variable or action whose effect we want to estimate.

In the meetup-style model, the treatment is `charter`.

```mermaid
flowchart LR
    treatment[charter] --> outcome[math SAT]
```

Important:

```text
charter != school quality
charter != school identity
charter != all school effects
```

### Outcome

The result variable we care about.

In the meetup-style model, the outcome is school-average SAT math.

```mermaid
flowchart LR
    treatment[charter] --> outcome[school average math SAT]
```

### Unit

The thing one row represents.

In this dataset, the main joined analysis uses school rows, not student rows.

```mermaid
flowchart LR
    student_row[student row] --> student_question[individual student question]
    school_row[school row] --> school_question[school average question]
```

Changing the unit changes the question.

### Population

The group the estimate is meant to describe.

Here, the population is not "all students everywhere." It is closer to:

```text
California schools with complete joined SAT, school-directory, and FRPM data.
```

```mermaid
flowchart LR
    observed[observed California schools] --> estimate[estimate]
    all_students[all students] -. not automatically .-> estimate
```

### Estimand

The exact causal quantity you want.

Example:

```text
Average effect of charter status on school-average SAT math score among California schools with reported SAT data.
```

```mermaid
flowchart LR
    question[causal question] --> estimand[exact target quantity]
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

The method used to produce the estimate: regression, matching, weighting, instrumental variables, and so on.

```mermaid
flowchart LR
    data[school data] --> estimator[estimator]
    graph_node[graph assumptions] --> estimator
    estimator --> estimate[estimate]
```

### Causal Graph / DAG

A graph of assumed causal relationships.

DAG means directed acyclic graph:

- directed: arrows have direction
- acyclic: arrows do not loop back to the same place

```mermaid
flowchart LR
    pct_frpm[pct_frpm] --> charter[charter]
    pct_frpm --> math_sat[math SAT]
    charter --> math_sat
```

The graph is an assumption, not proof.

### Node

A variable in the graph.

```mermaid
flowchart LR
    pct_frpm[pct_frpm is a node]
```

### Edge / Arrow

An assumed direct causal path from one node to another.

```mermaid
flowchart LR
    pct_frpm[pct_frpm] --> math_sat[math SAT]
```

An arrow does not mean the effect is large. It only means the path exists in the assumed graph.

### Confounder

A variable that affects both treatment and outcome.

If not handled, it can make treatment look causal even when it is not.

```mermaid
flowchart LR
    confounder[pct_frpm] --> treatment[charter]
    confounder --> outcome[math SAT]
    treatment --> outcome
```

Plain English:

```text
If FRPM affects both whether a school is charter and its SAT average, then a raw charter/SAT comparison is mixed with FRPM differences.
```

### Backdoor Path

A non-causal path from treatment to outcome through a common cause.

```mermaid
flowchart LR
    treatment[charter] <-- confounder[pct_frpm] --> outcome[math SAT]
```

The path `charter <- pct_frpm -> math_sat` is a backdoor path.

### Adjustment / Control

Using data or a model to compare treated and untreated cases that are similar on selected variables.

```mermaid
flowchart LR
    pct_frpm[pct_frpm adjusted] --> charter[charter]
    pct_frpm --> math_sat[math SAT]
    charter --> math_sat
```

Plain English:

```text
Adjusting for pct_frpm means comparing charter and non-charter schools with similar FRPM levels.
```

Controls are not automatically good. Controlling for the wrong variable can create bias or change the causal question.

### Bad Control

A variable that should not be adjusted for in the current causal question.

Common bad controls are:

- variables caused by the treatment when you want the total effect
- selection variables
- variables measured after the outcome
- variables that are almost the outcome itself

```mermaid
flowchart LR
    charter[charter] --> enrollment[enrollment after school choice]
    enrollment --> math_sat[math SAT]
```

If enrollment is partly caused by charter status, controlling for enrollment can block part of the charter effect.

### Mediator

A variable on the causal path from treatment to outcome.

```mermaid
flowchart LR
    charter[charter] --> test_taker_rate[test taker rate]
    test_taker_rate --> math_sat[math SAT]
```

Two different questions:

```text
Total effect:
charter affects math SAT through all pathways, including test_taker_rate.

Direct effect after controlling for test_taker_rate:
charter affects math SAT excluding the pathway through test_taker_rate.
```

Neither is automatically right. Pick based on the question.

### Collider

A variable caused by two other variables.

Controlling for a collider can create a false association.

```mermaid
flowchart LR
    charter[charter] --> selected[selected into SAT sample]
    motivation[student motivation] --> selected
    motivation --> math_sat[math SAT]
```

If you condition on SAT selection, charter and student motivation can become associated inside that selected sample, even if they were not associated before selection.

### Selection Bias

Bias caused by which rows enter the dataset or which outcomes are observed.

In SAT data, scores are only observed among SAT takers and are suppressed for schools with too few test takers.

```mermaid
flowchart LR
    school_context[school context] --> selected[SAT taker / reported score]
    ability[student ability] --> selected
    ability --> sat_score[SAT score]
```

### Omitted Variable

A relevant variable missing from the model.

```mermaid
flowchart LR
    prior_ability[prior ability] --> school_choice[school choice]
    prior_ability --> sat_score[SAT score]
    school_choice --> sat_score
```

Missing omitted variables can make an estimate too large, too small, zero, or wrong-signed.

### Unobserved Confounding

Confounding from a variable you do not observe.

```mermaid
flowchart LR
    family_resources[family resources] --> school_choice[school choice]
    family_resources --> sat_score[SAT score]
    school_choice --> sat_score
```

DoWhy cannot adjust for a confounder that is missing from the data unless the design has another identification strategy.

### Proxy

A measured variable used as an imperfect stand-in for something else.

Example: `pct_frpm` is a rough proxy for socioeconomic composition. It is not full family background.

```mermaid
flowchart LR
    true_ses[true socioeconomic background] --> proxy[pct_frpm]
    true_ses --> outcome[SAT score]
```

Proxies can help, but they do not solve the missing-variable problem completely.

### Measurement Error

The observed variable is noisy or incomplete.

```mermaid
flowchart LR
    true_quality[true school quality] --> observed[observed school proxy]
    noise[measurement noise] --> observed
```

Measurement error can weaken or distort estimates.

### Reverse Causality

The apparent cause may actually be caused by the outcome or by earlier versions of the outcome.

```mermaid
flowchart LR
    prior_scores[prior SAT reputation] --> family_choice[family school choice]
    family_choice --> current_scores[current SAT average]
```

Timing matters. Cause must come before effect.

### Counterfactual

What would have happened to the same unit under a different treatment.

```mermaid
flowchart LR
    same_student[same student] --> factual[attends school A]
    same_student -. impossible to observe together .-> counterfactual[attends school B]
```

Causal inference is hard because we never observe both worlds for the same student at the same time.

### Intervention

A deliberate change to treatment, written as `do(X = x)` in causal notation.

```mermaid
flowchart LR
    intervention[assign student to school A] --> outcome[SAT score]
    background[student background] --> outcome
```

Intervention is different from passively observing which school a family chose.

### Identification

Showing that the causal estimand can be computed from the observed data under the graph assumptions.

```mermaid
flowchart LR
    graph_node[graph] --> identification[identification]
    data[observed school data] --> identification
    identification --> estimable[effect can be estimated]
```

If an effect is not identifiable, a bigger regression does not fix the causal question.

### Backdoor Adjustment

A strategy that controls for sufficient confounders to block backdoor paths.

```mermaid
flowchart LR
    pct_frpm[pct_frpm] --> charter[charter]
    pct_frpm --> math_sat[math SAT]
    charter --> math_sat
```

Adjustment set:

```text
control for pct_frpm
```

Only valid if the graph and measured variables are adequate.

### Frontdoor Strategy

A strategy that uses an observed mechanism when unobserved confounding affects treatment and outcome.

```mermaid
flowchart LR
    U[unobserved background] --> charter[charter]
    U --> math_sat[math SAT]
    charter --> mechanism[observed mechanism]
    mechanism --> math_sat
```

Frontdoor identification needs strong assumptions. Do not assume it applies just because a mechanism exists.

### Instrumental Variable

A variable that affects treatment, affects outcome only through treatment, and is not confounded with the outcome.

School lottery offers are a common education example when they are available.

```mermaid
flowchart LR
    lottery[lottery offer] --> attended[school attended]
    attended --> sat_score[SAT score]
    background[family background] --> attended
    background --> sat_score
```

A valid instrument is powerful but hard to defend.

### Randomized Experiment

Treatment is assigned randomly, so treatment is independent of pre-treatment confounders in expectation.

```mermaid
flowchart LR
    random[random assignment] --> school_assignment[school or class assignment]
    school_assignment --> outcome[test score]
    background[background factors] --> outcome
```

Randomization is usually stronger causal evidence than observational adjustment.

### Observational Study

Treatment is not randomly assigned. The analyst must model or design around confounding.

```mermaid
flowchart LR
    background[family and location background] --> school_choice[school choice]
    background --> sat_score[SAT score]
    school_choice --> sat_score
```

The California SAT school dataset is observational.

### Average Treatment Effect

The average effect across a population.

```mermaid
flowchart LR
    student1[effect +20] --> average[average effect]
    student2[effect 0] --> average
    student3[effect -5] --> average
```

The average can be near zero even when some students have real positive or negative effects.

### Conditional Average Treatment Effect

The average effect within a subgroup.

```mermaid
flowchart LR
    school_factor[school factor] --> low_frpm[effect in low FRPM schools]
    school_factor --> high_frpm[effect in high FRPM schools]
```

Useful when effects differ by context.

### Individual Treatment Effect

The effect for one student.

```mermaid
flowchart LR
    student[one student] --> effect[effect for that student]
```

This is usually much harder to estimate than an average effect.

### Heterogeneous Effects

The treatment effect differs across groups or students.

```mermaid
flowchart LR
    school_factor[school factor] --> group_a[group A effect positive]
    school_factor --> group_b[group B effect zero]
    school_factor --> group_c[group C effect negative]
```

Heterogeneity is one reason an average effect can be misleading.

### Positivity / Overlap

For each relevant type of school, there must be some treated and some untreated examples.

```mermaid
flowchart LR
    high_frpm[high FRPM schools] --> charter_exists[charter examples exist]
    high_frpm --> noncharter_exists[non-charter examples exist]
```

If all high-poverty schools are one treatment type and all low-poverty schools are another, the comparison is weak.

### SUTVA / Interference

SUTVA is a technical assumption with two parts:

- one student's treatment does not affect another student's outcome
- the treatment is well-defined

Schools often violate this because peers affect each other.

```mermaid
flowchart LR
    student_A[student A school experience] -. peer spillover .-> student_B[student B SAT score]
```

### Ecological Fallacy / Aggregation Bias

A relationship at the group level may not hold at the individual level.

```mermaid
flowchart LR
    school_avg[school average SAT] --> aggregate_claim[aggregate claim]
    student_score[individual SAT] --> individual_question[individual claim]
```

School-average data cannot directly answer what would happen to a particular student.

### Statistical Significance

A measure of whether an estimate is unlikely under a null statistical model, given assumptions.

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
    effect_size[effect size] --> decision[school or policy decision]
    uncertainty[uncertainty] --> decision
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
    graph_A[graph A] --> estimate1[estimate 1]
    graph_B[graph B] --> estimate2[estimate 2]
    graph_C[graph C] --> estimate3[estimate 3]
```

If the estimate moves a lot, the conclusion should be cautious.

### Causal Discovery

Trying to learn graph structure from data.

```mermaid
flowchart LR
    school_data[school data] --> algorithm[discovery algorithm]
    algorithm --> proposed_graph[proposed graph]
```

Causal discovery can suggest graphs, but it does not remove the need for domain assumptions.

### Data-Generating Process

The real process that produced the data.

```mermaid
flowchart LR
    true_process[true school and student process] --> observed_data[observed school data]
    observed_data --> model[model]
```

In synthetic data, we know the data-generating process. In real data, we only approximate it.

## Current School/SAT Conclusion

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

The current experiment pattern:

```text
pct_frpm and participation/context controls matter a lot.
charter itself is unstable once model assumptions change.
```

## Final Heuristic

Use this decision rule:

```text
1. Correlation present?
   Good. Ask whether it is causal, confounded, selected, geographic, or compositional.

2. Correlation absent?
   Be skeptical of a large simple average effect, but check for heterogeneity, nonlinearity, bad timing, selection, aggregation, and measurement error.

3. DoWhy finds an effect?
   Treat it as evidence under the graph, not final proof.

4. DoWhy does not find an effect?
   Treat it as failure to find an effect under that graph, not proof of no causality.

5. Result changes under plausible graphs?
   The conclusion should be about fragility and assumptions, not a broad real-world claim.

6. Need to control for something?
   Control for pre-treatment causes of both treatment and outcome.
   Be careful with variables caused by treatment.
   Avoid colliders and selection variables unless the estimand explicitly requires them.
```

```mermaid
flowchart TD
    terms[understand school variables] --> association[check association]
    association --> graph_node[draw graph]
    graph_node --> identify[identify estimand]
    identify --> estimate[estimate effect]
    estimate --> refute[refute / sensitivity]
    refute --> narrow[make narrow claim]
    narrow --> missing[state missing variables]
```
