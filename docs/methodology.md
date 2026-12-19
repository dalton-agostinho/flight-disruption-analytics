# Methodology

## Question

Can we estimate, before departure, the probability that a flight arrives 15 minutes or more late,
and which factors drive that probability?

## Population

Flights that were flown (not cancelled, not diverted) and have a known arrival delay.
Cancellations are analysed separately through KPIs, because the outcome of a cancelled flight is not an arrival delay.

## Target

`ArrDel15`, equal to 1 when the arrival delay is at least 15 minutes. This is the standard definition used by the BTS.

## Features and leakage control

Only information known before departure is used: carrier, origin, destination, month, day of week,
scheduled departure hour and distance. Actual times and delay-cause columns describe the outcome and are excluded.
High-cardinality categories (airports) are capped to the 200 most frequent values in the training data,
and the rest are grouped as `OTHER`.

## Validation

A time-based split: the test set contains the latest dates. This mirrors real use, where the model predicts the future,
and avoids the optimism of random splits.

## Metrics

- **ROC AUC:** ranking quality. 0.5 means no skill.
- **PR AUC:** useful when late flights are the minority. The no-skill value is the late-arrival rate.
- **Brier score:** quality of the probabilities, compared with always predicting the average rate.
- **Calibration table:** predicted versus observed late rate by decile.

## Explainability

Permutation importance on a sample of the test set: how much ROC AUC drops when one feature is shuffled.
It describes the model and is not proof of cause and effect.

## Limitations

- Weather, aircraft rotation and air traffic restrictions are not in version 0.1, so skill is expected to be modest.
- Results describe US domestic flights and may not apply to other regions.
- Carrier and airport effects can reflect operations that change over time. Retrain regularly.
- The synthetic sample is for testing only. Its results say nothing about real flights.

## Roadmap

1. Run on a full year of BTS data and report real metrics.
2. Add hourly METAR weather at the origin and destination.
3. Add previous-flight delay features, where the data allows.
4. Compare with a logistic regression baseline.
5. Publish the Power BI dashboard.
