# Metrics Used In The School Causality Experiments

This note explains the numbers used in the school/SAT experiments: correlation, regression coefficients, standard errors, p-values, R2, OLS diagnostics, and DoWhy estimates.

The examples use the California school data in this repository.

## The Three Layers

There are three different kinds of numbers in the discussion.

```text
1. Correlation:
   Do two variables move together?

2. OLS regression coefficient:
   What is the estimated relationship with the outcome, possibly after adjusting for other variables?

3. DoWhy estimate:
   What is the graph-conditioned causal estimate under the supplied assumptions?
```

```mermaid
flowchart LR
    data[school data] --> corr[correlation]
    data --> ols[OLS regression]
    graph[causal graph] --> dowhy[DoWhy estimate]
    data --> dowhy
```

Do not read all three as the same thing.

## Correlation

Correlation measures how two variables move together.

Range:

```text
-1.0  perfect negative linear relationship
 0.0  no linear relationship
+1.0  perfect positive linear relationship
```

Rough scale:

```text
0.00 to 0.10   almost none
0.10 to 0.30   weak
0.30 to 0.50   moderate
0.50 to 0.70   strong
0.70 to 1.00   very strong
```

Negative means:

```text
as one variable goes up, the other tends to go down
```

Positive means:

```text
as one variable goes up, the other tends to go up
```

### Correlations In This Dataset

For school-average SAT math:

```text
corr(charter, math_sat)          = -0.172
corr(pct_frpm, math_sat)         = -0.790
corr(test_taker_rate, math_sat)  =  0.102
corr(county_frpm_mean, math_sat) = -0.442
corr(log_enrollment, math_sat)   =  0.263
```

Interpretation:

```text
charter:
  weak negative raw association with math SAT

pct_frpm:
  very strong negative raw association with math SAT

test_taker_rate:
  weak positive raw association with math SAT

county_frpm_mean:
  moderate negative raw association with math SAT

log_enrollment:
  weak-to-moderate positive raw association with math SAT
```

Why this matters:

```text
pct_frpm has much stronger raw association with math_sat than charter does.
```

Correlation is normalized, so it has no units. It is useful for comparing association strength across variables.

It is not causal proof.

```mermaid
flowchart LR
    pct_frpm[pct_frpm] --- math_sat[math SAT]
    charter[charter] --- math_sat
```

## Regression Coefficient

A coefficient is the estimated size and direction of a variable's relationship with the outcome in a model.

If the model is:

```text
math_sat ~ charter
```

then the `charter` coefficient means:

```text
average math SAT difference between charter and non-charter schools
```

Because:

```text
charter = 0 means non-charter
charter = 1 means charter
```

### Why Coefficients Are In SAT Points

Regression coefficients are in the units of the outcome by default.

Here the outcome is:

```text
math_sat = average SAT math points
```

So the coefficient is measured in:

```text
SAT math points
```

Example:

```text
charter coefficient = -7.18
```

means:

```text
about 7.18 lower SAT math points
```

It does not mean:

```text
7.18 percent lower
```

### Why Not Percent?

Ordinary regression keeps the original outcome scale:

```text
predicted math_sat = intercept
                   + b1 * charter
                   + b2 * pct_frpm
                   + b3 * enrollment
```

If `math_sat` is in points, the coefficients are in points.

This is standard practice because original units are often easiest to interpret.

You can convert manually:

```text
charter coefficient = -7.18
mean math_sat       = 481.2

-7.18 / 481.2 = -0.0149 = about -1.5%
```

But SAT points are usually clearer than percent.

### Raw Charter Coefficient

Model:

```text
math_sat ~ charter
```

Result:

```text
charter coefficient = -29.62
```

Plain English:

```text
Charter schools have about 29.62 lower average SAT math points than non-charter schools in the raw one-variable model.
```

This is not causal. It is raw association expressed as a model coefficient.

### Adjusted Charter Coefficient

Model:

```text
math_sat ~ charter + pct_frpm + log_k12_enrollment
```

Result:

```text
charter coefficient = -7.18
```

Plain English:

```text
Among schools with similar FRPM levels and similar log enrollment, charter schools are estimated to have about 7.18 lower average SAT math points.
```

This is an adjusted association. It is still not final causal proof.

## R2

R2 measures how much variation in the outcome the model explains.

Range:

```text
0.0 = explains none of the observed outcome variation
1.0 = explains all of the observed outcome variation
```

Formula:

```text
R2 = 1 - RSS / TSS
```

Where:

```text
RSS = residual sum of squares
    = sum((actual_y - predicted_y)^2)

TSS = total sum of squares
    = sum((actual_y - mean_y)^2)
```

So:

```text
R2 = 1 - unexplained variation / total variation
```

### Tiny Example

Actual SAT math scores:

```text
480, 500, 520
```

Mean:

```text
500
```

Total variation around the mean:

```text
(480 - 500)^2 + (500 - 500)^2 + (520 - 500)^2
= 400 + 0 + 400
= 800
```

A model predicts:

```text
485, 500, 515
```

Unexplained variation:

```text
(480 - 485)^2 + (500 - 500)^2 + (520 - 515)^2
= 25 + 0 + 25
= 50
```

R2:

```text
1 - 50 / 800 = 0.9375
```

Meaning:

```text
the model explains 93.75% of the observed variation
```

### R2 In This Dataset

For `math_sat`:

```text
charter only:
  R2 = 0.029

pct_frpm only:
  R2 = 0.625

charter + pct_frpm + log enrollment:
  R2 = 0.652

+ test_taker_rate:
  R2 = 0.660

+ county_frpm_mean:
  R2 = 0.673

county fixed effects:
  R2 = 0.711
```

Interpretation:

```text
charter alone explains about 2.9% of math SAT variation.
pct_frpm alone explains about 62.5%.
context and fixed effects add more.
```

That is why we say FRPM/composition and context are central to the observed pattern.

R2 is not causal proof. It only says how well the model explains observed variation.

## Standard Error

The standard error measures uncertainty around a coefficient.

Example:

```text
charter coefficient = +2.09
standard error      =  7.09
```

Plain English:

```text
The estimate is small relative to its uncertainty.
```

That means the data do not give a precise positive charter signal in that model.

Rough intuition:

```text
coefficient much larger than standard error:
  more precise estimate

coefficient similar to or smaller than standard error:
  noisy estimate
```

## P-Value

A p-value is a statistical diagnostic for the null hypothesis, often:

```text
coefficient = 0
```

Small p-values mean the observed estimate would be unlikely under that null model.

Rough convention:

```text
p < 0.05 is often called statistically significant
```

But:

```text
statistical significance != causal validity
statistical significance != practical importance
```

Example:

```text
background proxy model:
  charter coefficient = +2.09
  p-value = 0.768
```

Plain English:

```text
This is not statistically distinguishable from zero.
```

## OLS Diagnostic Models

OLS means ordinary least squares regression.

In this repo, the OLS models are diagnostic comparisons. They help us see how the `charter` coefficient moves as we add controls.

They answer:

```text
What is the adjusted association under this set of variables?
```

They do not automatically answer:

```text
What is the true causal effect?
```

### Charter Coefficient Movement

For `math_sat`:

```text
charter only:                         -29.62
with FRPM + log enrollment:            -7.18
with participation:                   -11.09
with county FRPM context:             -10.11
with county fixed effects:             -8.82
with school-factor proxy block:        -0.01
with background proxy model:           +2.09
```

This movement is why we say:

```text
charter is unstable once model assumptions change
```

A stable signal would look more like:

```text
-9, -10, -8, -9, -10
```

Instead, the coefficient moves from a strong raw negative association to smaller adjusted negatives, then nearly zero or slightly positive in richer proxy models.

## Explaining The Two Proxy-Block Results

### School Proxy Block: `charter = -0.01`

Model idea:

```text
math_sat ~ charter
         + pct_frpm
         + test_taker_rate
         + magnet
         + nontraditional
         + k12_school
         + virtual_p
         + virtual_f
         + direct_funded_charter
         + log_k12_enrollment
```

Result:

```text
charter coefficient ≈ -0.01 SAT math points
```

Plain English:

```text
After comparing schools with similar FRPM, SAT participation, size, and observed school-directory features, the remaining charter/non-charter difference is basically zero.
```

This does not prove charter has zero causal effect.

It means:

```text
In this diagnostic model, the information that was previously attached to the charter label is mostly explained by other observed school attributes.
```

The proxy block includes:

```text
magnet status
nontraditional school status
K-12 vs high-school-only structure
virtual status
direct charter funding
school size
```

So the simple `charter` variable may have been partly standing in for those school-type and operating-structure differences.

### Background / Context Proxy Model: `charter = +2.09`

Model idea:

```text
math_sat ~ charter
         + pct_frpm
         + county_frpm_mean
         + test_taker_rate
         + magnet
         + nontraditional
         + k12_school
         + virtual_p
         + virtual_f
         + direct_funded_charter
         + log_k12_enrollment
```

This adds:

```text
county_frpm_mean = average FRPM level in the county
```

Result:

```text
charter coefficient ≈ +2.09 SAT math points
standard error      ≈  7.09
p-value             ≈  0.768
```

Plain English:

```text
After accounting for student composition, SAT participation, school-directory proxies, school size, and county poverty context, the remaining charter/non-charter difference is slightly positive but very small and very uncertain.
```

So this is best read as:

```text
no stable charter-specific signal in this diagnostic model
```

Not as:

```text
charter has a positive causal effect
```

## DoWhy Estimate

DoWhy uses a causal graph.

The baseline graph says:

```text
pct_frpm -> charter
pct_frpm -> math_sat
k12_enrollment -> charter
k12_enrollment -> math_sat
charter -> math_sat
```

```mermaid
flowchart LR
    pct_frpm[pct_frpm] --> charter[charter]
    pct_frpm --> math_sat[math SAT]
    enrollment[k12 enrollment] --> charter
    enrollment --> math_sat
    charter --> math_sat
```

Under that graph, DoWhy identifies the adjustment set and estimates:

```text
charter effect on math_sat ≈ -8.83
```

This matches the equivalent regression because the graph tells DoWhy to adjust for `pct_frpm` and `k12_enrollment`.

Question answered:

```text
Under this graph, what is the estimated causal effect?
```

Still not final proof because:

```text
the graph may be wrong
important variables may be missing
the data are aggregate
SAT participation is selected
charter is not random
```

## Where Each Number Belongs

Use this map:

```text
Correlation:
  two-variable normalized association
  example: corr(pct_frpm, math_sat) = -0.790

OLS coefficient:
  relationship in outcome units, possibly adjusted
  example: charter coefficient = -7.18 SAT math points

R2:
  share of outcome variation explained by the whole model
  example: pct_frpm only R2 = 0.625

DoWhy estimate:
  graph-conditioned causal estimate under assumptions
  example: baseline DoWhy estimate = -8.83
```

## Final Reading For This Repo

The numbers support this narrow interpretation:

```text
Most observed SAT math variation is much more aligned with FRPM/composition and context than with charter status.
The charter estimate changes depending on what else the model represents.
Therefore, charter is not a stable isolated signal in this aggregate dataset.
```

They do not support:

```text
school does not matter
charter has no effect
charter has a positive or negative causal effect for every student
```
