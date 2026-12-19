# Data dictionary and KPI definitions

## Input columns (BTS style)

| Column | Meaning | Used for |
| --- | --- | --- |
| FlightDate | Scheduled date of the flight | Calendar features, time split, KPIs |
| Reporting_Airline | Carrier code | Feature, KPI grouping |
| Origin, Dest | Airport codes | Features, KPI grouping |
| CRSDepTime | Scheduled departure time, hhmm | DepHour feature |
| Distance | Distance in miles | Feature |
| ArrDelay | Arrival delay in minutes (negative = early) | KPI; target is derived from it |
| ArrDel15 | 1 if arrival delay is 15 minutes or more | Model target |
| Cancelled, Diverted | 1 if the flight was cancelled or diverted | Population filters, KPIs |
| CarrierDelay, WeatherDelay, NASDelay, SecurityDelay, LateAircraftDelay | Delay minutes by cause | Cause KPIs only. Never a model feature |

## Derived features

| Feature | Definition |
| --- | --- |
| Month | Calendar month, 1 to 12 |
| DayOfWeek | Monday = 1 to Sunday = 7 |
| DepHour | Scheduled departure hour, 0 to 23 |

## KPI reference sheets

Each KPI is documented like an M&E indicator: definition, calculation, unit, source and frequency.

### On-time rate

- **Definition:** share of flown flights that arrived less than 15 minutes late.
- **Calculation:** 1 minus (flights with ArrDel15 = 1) divided by (flights not cancelled and not diverted).
- **Unit:** proportion, 0 to 1. **Source:** BTS. **Frequency:** monthly.
- **Disaggregation:** carrier, origin airport, month.

### Cancellation rate

- **Definition:** share of scheduled flights that were cancelled.
- **Calculation:** cancelled flights divided by all scheduled flights.
- **Unit:** proportion, 0 to 1. **Source:** BTS. **Frequency:** monthly.
- **Disaggregation:** carrier, origin airport, month.

### Average arrival delay

- **Definition:** mean arrival delay of flown flights, in minutes. Early arrivals count as negative values.
- **Unit:** minutes. **Source:** BTS. **Frequency:** monthly.

### Delay cause share

- **Definition:** share of total delay minutes attributed to each cause in a month.
- **Calculation:** minutes for a cause divided by the sum of minutes of all causes.
- **Caveat:** causes are only recorded for delayed flights and follow the carrier reporting rules.
