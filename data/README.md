# Data documentation

## Dataset record
| Field | Value |
|---|---|
| Title | Vehicle Miles Traveled (`TRFVOLUSM227NFWA`) |
| Provider | U.S. Federal Highway Administration, via FRED (Federal Reserve Bank of St. Louis) |
| Source URL | https://fred.stlouisfed.org/series/TRFVOLUSM227NFWA |
| Access date | 23 December 2026 |
| Licence | Public domain, citation requested |
| Time range | January 1970 to September 2026 |
| Frequency | Monthly, dated on the first of the month, not seasonally adjusted |
| Observations | 681 |
| Target and horizon | Total monthly vehicle miles traveled, 12 months ahead |

## Columns in `raw/TRFVOLUSM227NFWA.csv`
| Column | Meaning |
|---|---|
| `observation_date` | First day of the month, `YYYY-MM-DD` |
| `TRFVOLUSM227NFWA` | Vehicle miles traveled that month, millions of miles |

## Quality checks (notebook 01)
- **Duplicates, gaps, missing or non-positive values:** none.
- **Range:** 77,442 to 297,689 million miles.
- **Unusual values:** April 2020 was 39% below April 2019 because of COVID-19. It is real behaviour, so it is kept.
- **Suitability:** the 669 months before the test period cover about 56 yearly cycles, enough for a 12-month horizon with separate validation and test periods.

## Preparation and split (notebook 02)
Parse the dates, sort, set a monthly calendar and check for gaps. No values are changed.

| Part | Period | Months |
|---|---|---:|
| Train | 1970-01 to 2024-09 | 657 |
| Validation | 2024-10 to 2025-09 | 12 |
| Test (reserved before pattern exploration) | 2025-10 to 2026-09 | 12 |

## Files created in `processed/`
| File | Created by | Content |
|---|---|---|
| `vmt_monthly.csv` | 02 | Prepared monthly series |
| `split_record.csv` | 02 | Split dates |

## Getting the data again
Use the committed CSV to reproduce the reported results. A newer FRED download may add months, which moves the split, and may contain revised values.
