# Official Life Tables Dataset (SSA 2023 · UK ONS 2022–2024 · UN WPP 2024)

Clean, machine-readable, SHA-256-verified national and global adult period life tables transcribed directly from official government and United Nations statistical releases—zero interpolation, zero synthetic habit adjustments.

Maintained alongside [Your Death Clock](https://yourdeathclock.com/), an ad-free, browser-local life-table calculator ([Methodology](https://yourdeathclock.com/methodology/) · [Interactive Age Table](https://yourdeathclock.com/life-expectancy-by-age/) · [237-Country Comparator](https://yourdeathclock.com/life-expectancy-by-country/) · [Odds of Living to 100](https://yourdeathclock.com/odds-of-living-to-100/)).

## Included Files

| File | Coverage | Exact Columns | Upstream License |
|---|---|---|---|
| `data/ssa-period-life-table-2023.csv` | United States, exact ages 18–110 | `age,male_remaining_years,female_remaining_years` (`ex`) | Public domain (U.S. SSA 2026 Trustees Report) |
| `data/ons-uk-period-life-table-2022-2024.csv` | United Kingdom, exact ages 18–100 | `age,male_remaining_years,female_remaining_years` (`ex`) | Open Government Licence v3.0 (UK ONS) |
| `data/un-wpp-2024-life-table.json` | 237 countries & areas, ages 18–100 | Observed 2023 `ex` (remaining years) & `lx` (survivors per 100,000 births) | CC BY 3.0 IGO (UN DESA WPP 2024) |

## Verify Checksums Locally

```bash
node scripts/verify-checksums.mjs
```

Expected SHA-256 digests:

- `data/ssa-period-life-table-2023.csv`: `e1c6d05d9206d9ea780d265f16b5bc8cb6fe38fb5541508c3510eb665e05d2c3`
- `data/ons-uk-period-life-table-2022-2024.csv`: `69b6dcf73bc8110631a17f215bf653f329f16f8a1a245a0a4f81bdf1d117c90a`
- `data/un-wpp-2024-life-table.json`: `2db96c6607424f9a72e63e62e9a0a13ac05ccf6f9f63dc3958b7a6296380c00b`

## Rebuilding `un-wpp-2024-life-table.json`

The Python script `scripts/fetch-un-wpp-2024.py` documents how the UN WPP 2024 JSON snapshot is extracted directly from UN DESA's `WPP2024_Life_Table_Complete_Medium_{Male,Female}_1950-2023.csv.gz` archives.

## Upstream Attributions

- **U.S. Social Security Administration**: [Period Life Table, 2023](https://www.ssa.gov/oact/STATS/table4c6.html)
- **UK Office for National Statistics**: [National life tables: UK (2022–2024)](https://www.ons.gov.uk/peoplepopulationandcommunity/birthsdeathsandmarriages/lifeexpectancies/datasets/nationallifetablesunitedkingdomreferencetables)
- **UN Department of Economic and Social Affairs**: [World Population Prospects 2024](https://population.un.org/wpp/)

*Period life tables summarize observed cross-sectional mortality rates in a given release year and are population averages—never individual forecasts or medical advice.*
