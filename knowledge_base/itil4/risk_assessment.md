# Risk Assessment Framework

## Purpose

This framework defines how ChangeGPT evaluates risks associated with requests for change.

## Risk Factors

### Business Criticality

Evaluate:

- Customer impact
- Revenue impact
- Regulatory impact
- Service impact

Score:

0-3

### Environment Risk

Development = 0

QA = 1

UAT = 2

Production = 3

### Rollback Readiness

Rollback Available = 0

Rollback Not Available = 2

### Implementation Complexity

Simple = 0

Moderate = 1

Complex = 2

## Risk Score

Risk Score =
Business Criticality +
Environment Risk +
Rollback Readiness +
Implementation Complexity

## Risk Classification

1-3 = Low

4-6 = Medium

7-8 = High

9-10 = Critical

## Assessment Requirements

Every assessment must include:

- Risk Level
- Risk Score
- Business Impact
- Risk Justification
- Recommendations
- CAB Opinion