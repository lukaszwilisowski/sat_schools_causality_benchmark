# Basic Statistics And Correlation Rules Of Thumb

This note is the step before causal inference.

Use it when you have social, education, economic, product, or policy data and you are not yet sure whether a causal model is defensible.

The main idea:

```text
First describe the data.
Then estimate associations with uncertainty.
Only then ask whether a causal design is possible.
```

```mermaid
flowchart LR
    data[raw data] --> describe[describe population]
    describe --> visualize[plot distributions]
    visualize --> associate[estimate associations]
    associate --> uncertainty[standard errors and p-values]
    uncertainty --> design{credible causal design?}
    design -->|yes| causal[causal model]
    design -->|no| descriptive[descriptive association only]
```

## When This Is Not Yet Causal

Stay in descriptive or associational statistics when you cannot defend the causal question.

Common reasons:

- treatment is not clearly defined
- timing is unclear
- treatment was not randomly assigned
- important confounders are missing
- outcome is a proxy for the real outcome
- data are aggregated but the question is individual-level
- selection into the observed sample is strong
- the intervention is impossible or vague
- you cannot draw a plausible graph

Example cases from the school/SAT domain:

| Reason | School/SAT example | What you can still do |
| --- | --- | --- |
| treatment is not clearly defined | "School quality affects SAT" is too vague. Quality could mean teachers, curriculum, peer group, counseling, safety, admissions, resources, or SAT prep. | Pick a measurable treatment, such as charter status, class size, tutoring access, AP course availability, or school transfer. |
| timing is unclear | You observe SAT scores and current FRPM share in the same year, but you do not know whether the measured school context came before the student's SAT preparation. | Treat the result as cross-sectional association unless you can order variables in time. |
| treatment was not randomly assigned | Families choose schools based on income, location, motivation, prior achievement, peer networks, transport, and admissions rules. | Compare groups descriptively, then ask whether a quasi-experiment, lottery, panel, or stronger control set exists. |
| important confounders are missing | Student prior achievement, parental education, tutoring, motivation, language status, disability status, and neighborhood context are missing. | Report adjusted associations with observed proxies and explicitly list the missing confounders. |
| outcome is a proxy for the real outcome | Average SAT among test takers is used as a proxy for learning or school quality, but SAT also reflects selection, preparation, family resources, and who takes the test. | Say "average SAT among test takers," not "learning" or "school quality." |
| data are aggregated but the question is individual-level | The data show school averages, but the question is "Would my child do better at this school?" | Use aggregate conclusions only for aggregate questions, or find student-level data. |
| selection into the observed sample is strong | SAT scores are only observed for students who took the SAT, and schools with fewer than a reporting threshold may be suppressed. | Analyze participation rates and describe the observed sample before interpreting score differences. |
| the intervention is impossible or vague | "Make a school better" is not a well-defined intervention. Different actions could change teachers, funding, admissions, curriculum, or test prep. | Replace it with an actionable intervention, such as adding tutoring, reducing class size, or changing assignment policy. |
| you cannot draw a plausible graph | You cannot decide whether enrollment is a confounder, mediator, or outcome of charter status. | Stay descriptive, draw multiple possible graphs, and show how estimates change under each. |

The same dataset can be useful even when it is not causal. For example:

```text
Good descriptive question:
  Are schools with higher FRPM shares also schools with lower average SAT math scores among test takers?

Risky causal question:
  Does poverty cause lower SAT scores in this dataset?
```

The descriptive question can be answered with correlation, plots, and regression. The causal question needs a defensible graph, timing, measured confounders, and a credible intervention or design.

In those cases, do not say:

```text
X causes Y.
```

Prefer:

```text
X is associated with Y in this population, under this measurement and model.
```

```mermaid
flowchart LR
    x[X] --- y[Y]
    hidden[unobserved context] --> x
    hidden --> y
    selection[sample selection] --> observed[observed data]
    x --> observed
    y --> observed
```

## First-Step Analysis Checklist

For a new social or economic dataset, start here.

1. Define the unit of observation.

Examples:

```text
student
school
district
household
person-year
company-month
transaction
```

The unit matters because a school-level average cannot answer the same question as student-level records.

2. Define the population.

Ask:

```text
Who is included?
Who is excluded?
What time period?
What geography?
What sampling or suppression rules?
```

3. Classify every variable.

Use simple types:

```text
numeric continuous: income, SAT score, age
numeric count: number of test takers, visits, arrests
binary: charter yes/no, treated yes/no
categorical nominal: county, school type, industry
categorical ordinal: education level, rating 1-5
date/time: month, year, cohort
```

4. Check size and missingness.

Report:

```text
number of rows
number of columns
number of unique units
missing values per variable
group sizes
duplicates
impossible values
```

5. Plot each variable.

Use:

```text
histogram for continuous variables
bar chart for categorical variables
boxplot or violin plot by group
scatterplot for two numeric variables
line chart for time series
```

6. Summarize central tendency and spread.

For numeric variables:

```text
mean
median
standard deviation
variance
minimum and maximum
quantiles, especially p10, p25, p75, p90
```

For categorical variables:

```text
counts
shares
rare categories
```

7. Estimate simple associations.

Start with:

```text
correlation for numeric-numeric pairs
difference in means for binary treatment and numeric outcome
cross-tabulation for categorical-categorical pairs
simple regression for outcome ~ predictor
```

8. Add uncertainty.

Report:

```text
effect estimate
standard error
confidence interval
p-value when testing a specific null hypothesis
sample size used in the estimate
```

9. Stress-test the association.

Ask:

```text
Does it survive obvious controls?
Does it change across subgroups?
Is it driven by outliers?
Does it depend on one modeling choice?
Is the effect practically large?
```

10. Decide whether causal modeling is justified.

Only move to causal inference if treatment, outcome, timing, confounders, graph, and intervention meaning are clear enough to defend.

## Variable Diagnostics

### Numeric Variables

For each numeric variable, inspect shape and scale.

```mermaid
flowchart LR
    numeric[numeric variable] --> center[mean and median]
    numeric --> spread[variance and standard deviation]
    numeric --> shape[histogram]
    numeric --> outliers[outliers]
    numeric --> missing[missingness]
```

Useful checks:

```text
mean much larger than median -> right-skewed distribution
mean much smaller than median -> left-skewed distribution
standard deviation near 0 -> little variation
extreme min/max -> possible outlier or data error
many zeros -> consider zero-inflated process
```

### Categorical Variables

For each categorical variable, inspect group sizes.

```mermaid
flowchart LR
    category[categorical variable] --> counts[group counts]
    category --> shares[group shares]
    category --> rare[rare levels]
    rare --> merge[merge or drop only with a reason]
```

Warning signs:

```text
many tiny categories
one category dominates
categories with unclear meaning
codes mixed with labels
missing encoded as "unknown", 999, or blank
```

## Distribution Heuristics

Use distributions as modeling assumptions, not decoration.

| Data pattern | Common distribution/model | Example |
| --- | --- | --- |
| continuous, roughly symmetric | normal approximation, OLS | test scores, height |
| continuous, positive and skewed | log transform, gamma, log-normal | income, costs |
| binary outcome | Bernoulli, logistic regression | passed test, churned |
| count outcome | Poisson or negative binomial | visits, incidents |
| proportion from counts | binomial, logistic regression | pass rate, SAT participation rate |
| categories without order | multinomial methods | school type, county |
| ordered categories | ordinal models | rating 1-5 |
| time until event | survival models | time to churn |

```mermaid
flowchart TD
    outcome[what kind of outcome?]
    outcome --> numeric[continuous numeric]
    outcome --> binary[binary]
    outcome --> count[count]
    outcome --> category[categorical]
    numeric --> ols[mean, t-test, OLS]
    binary --> logit[proportion, chi-squared, logistic regression]
    count --> poisson[Poisson or negative binomial]
    category --> crosstab[cross-tab and chi-squared]
```

## Association Methods

### Numeric And Numeric

Use correlation and scatterplots.

```text
Pearson correlation:
  linear association, sensitive to outliers

Spearman correlation:
  rank association, useful for monotonic nonlinear relationships
```

Report:

```text
correlation coefficient
sample size
scatterplot
outlier sensitivity
```

### Binary Group And Numeric Outcome

Use difference in means.

Example:

```text
mean SAT in charter schools - mean SAT in non-charter schools
```

Common tests:

```text
t-test when comparing two group means
Welch t-test when variances or group sizes differ
Mann-Whitney U as a rank-based sensitivity check
```

Prefer Welch t-test by default for two-group mean comparisons because social data often have unequal group sizes and unequal variances.

### Categorical And Categorical

Use a contingency table.

Example:

```text
school type x high/low SAT participation
```

Common tests:

```text
chi-squared test for association in a contingency table
Fisher exact test for very small 2x2 tables
```

Use chi-squared when expected cell counts are not too small. A common rough rule is that expected counts should mostly be at least 5.

```mermaid
flowchart LR
    cat1[categorical X] --> table[cross-tabulation]
    cat2[categorical Y] --> table
    table --> chi[chi-squared test]
    table --> effect[effect size: risk difference, odds ratio, Cramer's V]
```

### Numeric Outcome With Multiple Predictors

Use regression.

```text
outcome ~ predictor + controls
```

Regression gives:

```text
coefficient estimate
standard error
confidence interval
p-value
R2
residual diagnostics
```

In observational social data, read regression coefficients as adjusted associations unless the causal assumptions are explicitly defended.

## P-Values

A p-value answers a narrow question:

```text
If the null hypothesis and model were true, how surprising would an estimate this extreme be?
```

It does not answer:

```text
Is the effect causal?
Is the effect important?
Is the model correct?
Is the result stable?
```

Typical null hypotheses:

```text
mean difference = 0
correlation = 0
regression coefficient = 0
two categorical variables are independent
```

Rough convention:

```text
p < 0.05: often called statistically significant
p >= 0.05: not statistically significant under that test
```

Better reporting:

```text
estimate = -8.8 SAT math points
95% CI = [-22.7, 5.1]
p = 0.21
n = 1250 schools
```

Interpretation:

```text
The estimated association is -8.8 points, but the uncertainty interval includes zero and also includes moderately negative values.
```

## Error Types

Statistical testing has two classic error types.

```mermaid
flowchart TD
    truth{true state}
    decision{study decision}
    truth -->|no real effect| null_true[null true]
    truth -->|real effect| effect_true[effect true]
    null_true -->|claim effect| type1[Type I error false positive]
    null_true -->|do not claim effect| correct1[correct non-detection]
    effect_true -->|claim effect| correct2[correct detection]
    effect_true -->|do not claim effect| type2[Type II error false negative]
```

Type I error:

```text
You claim an effect or association when the tested effect is not real.
```

Type II error:

```text
You miss an effect or association that is real.
```

Related terms:

```text
alpha:
  tolerated false positive rate, often 0.05

power:
  probability of detecting an effect of a specified size when it is real

beta:
  Type II error rate

power = 1 - beta
```

Practical warning:

```text
small sample -> high risk of Type II error
many tests -> high risk of Type I error
huge sample -> tiny unimportant effects can get tiny p-values
```

## Confidence Intervals

A confidence interval gives a range of effect sizes compatible with the estimate and model.

Prefer this question:

```text
What effect sizes are still plausible?
```

over this question:

```text
Is p below 0.05?
```

Example:

```text
estimate = 2 points
95% CI = [-3, 7]
```

Plain English:

```text
The estimate is small and uncertain. The data are compatible with a small negative, zero, or small positive association.
```

Example:

```text
estimate = 2 points
95% CI = [1, 3]
```

Plain English:

```text
The estimate is precise, but it may still be practically tiny.
```

## Practical Versus Statistical Significance

Always separate these.

```mermaid
flowchart LR
    estimate[effect estimate] --> statistical[p-value and CI]
    estimate --> practical[real-world size]
    statistical --> conclusion[interpretation]
    practical --> conclusion
```

Examples:

```text
0.5 SAT points with p < 0.001:
  statistically precise, probably not practically important

30 SAT points with p = 0.20:
  potentially meaningful size, but data are too uncertain

30 SAT points with p < 0.001 and stable design:
  statistically precise and potentially important
```

## Regression Heuristics

Use regression to summarize adjusted association.

For a continuous outcome:

```text
math_sat ~ charter + pct_frpm + log_enrollment
```

Read as:

```text
Among schools with similar FRPM and enrollment, how different is average math SAT for charter schools?
```

Do not automatically read as:

```text
What is the causal effect of charter status?
```

Checklist:

```text
Is the outcome continuous, binary, count, or categorical?
Are predictors measured before the outcome?
Are controls confounders, mediators, or colliders?
Are there enough observations per parameter?
Are standard errors robust to heteroskedasticity?
Are residuals pathological?
Are outliers driving the coefficient?
Does the estimate change under reasonable specifications?
```

Useful defaults:

```text
continuous outcome:
  OLS, consider HC3 robust standard errors

binary outcome:
  logistic regression, report marginal effects or predicted probabilities

count outcome:
  Poisson first, negative binomial if overdispersed

clustered data:
  cluster-robust standard errors or multilevel model

repeated time data:
  include time structure; do not pretend rows are independent
```

## Controls Are Not Always Good

Do not add every variable as a control.

```mermaid
flowchart LR
    confounder[confounder] --> treatment[treatment]
    confounder --> outcome[outcome]
    treatment --> mediator[mediator]
    mediator --> outcome
    treatment --> collider[collider]
    outcome --> collider
```

Control for likely confounders:

```text
variables that affect both treatment and outcome
```

Be careful controlling for mediators:

```text
variables caused by the treatment on the path to the outcome
```

Avoid controlling for colliders:

```text
variables caused by both treatment and outcome or by their causes
```

This is where statistics connects to causality. The same regression can be useful descriptive work and still be a bad causal model.

## Simple Decision Table

| Question | First method | Useful output |
| --- | --- | --- |
| What does this population look like? | descriptive statistics | n, means, medians, shares, missingness |
| Are two numeric variables related? | scatterplot, Pearson/Spearman correlation | correlation, plot, n |
| Do two groups differ on a numeric outcome? | difference in means, Welch t-test | mean difference, CI, p-value |
| Are two categorical variables associated? | cross-tab, chi-squared | proportions, chi-squared p-value, Cramer's V |
| Does association remain after controls? | regression | coefficient, robust SE, CI, p-value, R2 |
| Is prediction the goal? | train/test model | out-of-sample error |
| Is causality the goal? | causal graph and design | estimand, assumptions, sensitivity checks |

In the California SAT school dataset:

| Question | SAT-school version | First method | Useful output | Safe interpretation |
| --- | --- | --- | --- | --- |
| What does this population look like? | What are the schools with complete SAT, directory, and FRPM data? | descriptive statistics | 1,250 joined school rows; 211 charter and 1,039 non-charter; mean `math_sat`; mean `pct_frpm`; median `k12_enrollment`; missingness and suppression notes | This describes the observed school-level analysis sample, not all California students. |
| Are two numeric variables related? | Is `pct_frpm` related to `math_sat`? Is `test_taker_rate` related to `math_sat`? | scatterplot, Pearson/Spearman correlation | correlation, plot, n, outlier check | Higher or lower values move together in the observed schools; this is not proof that changing FRPM or participation would change SAT scores. |
| Do two groups differ on a numeric outcome? | Do charter and non-charter schools differ in average `math_sat`? | group means, mean difference, Welch t-test | mean `math_sat` by `charter`, difference in SAT points, CI, p-value | This is the raw charter/non-charter SAT gap among observed schools. It does not adjust for FRPM, geography, selection, or prior achievement. |
| Are two categorical variables associated? | Is `charter` status associated with county, school type, magnet status, or funding type? | cross-tab, chi-squared | group proportions, chi-squared p-value, Cramer's V | The school categories are distributed differently across contexts; this helps identify possible confounding or imbalance. |
| Does association remain after controls? | Is `charter` still associated with `math_sat` after `pct_frpm`, enrollment, participation, and geography/context controls? | OLS with robust standard errors | charter coefficient in SAT points, robust SE, CI, p-value, R2 | This is an adjusted association unless the graph and controls are defended as a causal design. |
| Is prediction the goal? | Can we predict school-average `math_sat` from FRPM, participation, enrollment, county, and school-directory variables? | train/test regression or regularized model | test RMSE/MAE, calibration, feature importance or coefficients | Useful for prediction or description; predictive accuracy does not identify causes. |
| Is causality the goal? | Does charter status, school quality, or another school mechanism cause a change in SAT outcomes? | causal graph plus stronger design | estimand, treatment definition, timing, adjustment set, sensitivity checks | The current aggregate SAT data are weak for broad causal claims; they mainly support narrow graph-conditioned estimates and critique of overclaims. |

## Minimal Reporting Template

For each key result, write:

```text
Population:
  1,250 California schools with complete SAT, school, and FRPM data.

Outcome:
  school-average SAT math score among SAT test takers.

Predictor:
  charter indicator.

Estimate:
  charter schools have X lower/higher average math SAT points than non-charter schools.

Uncertainty:
  standard error, 95% confidence interval, p-value.

Model:
  raw difference / correlation / regression with listed controls.

Interpretation:
  descriptive association unless causal assumptions are defended.

Limitations:
  aggregate data, selection into SAT taking, missing student-level confounders.
```

## The Safe Heuristic

When you first see a social or economic dataset:

```text
1. What is one row?
2. Who is the population?
3. What is missing or selected?
4. What are the distributions and group sizes?
5. What is the raw association?
6. How uncertain is it?
7. Is it practically large?
8. Does it survive obvious robustness checks?
9. Can I draw and defend a causal graph?
10. If not, report association only.
```

Final rule:

```text
Good descriptive statistics are not a weaker version of causality.
They are the foundation that tells you whether a causal question is even ready to be asked.
```
