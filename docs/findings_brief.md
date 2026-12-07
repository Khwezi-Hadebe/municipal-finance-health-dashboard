# Findings brief: the financial health of South Africa's metros, FY2020 to FY2025

Ziyanda Hadebe, December 2026

## Summary

I compared the eight metros on spending, irregular expenditure and revenue collection, using the audited figures they submit to National Treasury (Municipal Money API) and the norms in MFMA Circular 71. Five things stand out:

1. Only Cape Town reliably collects what it bills. Its collection rate has been around 100% every year. Ekurhuleni is close (median 92%). Buffalo City and Mangaung collect roughly three rand in every four they bill.
2. Debtor books are growing faster than billing. Nelson Mandela Bay's debtors grew from R7.9 billion in FY2021 to R20.4 billion in FY2025 while its billing grew from R9.0 billion to R12.6 billion. Mangaung is owed more than 1.5 years of billing (607 debtor days in FY2024).
3. The metros disclose about R10 billion of irregular expenditure a year (R10.4 billion in FY2023 and R10.3 billion in FY2024). Nelson Mandela Bay has been at 9% to 13% of operating spending in every year, and Buffalo City at 12% to 19% in the last two years. Ekurhuleni and Cape Town are well below 2%.
4. Capital budgets go unspent while operating budgets are overspent. Only Ekurhuleni consistently spends 95% to 100% of its capital budget. Tshwane spent 44% in FY2024 and 31% in FY2025. Mangaung, Buffalo City and eThekwini spent more than their operating budget in all six years.
5. The data itself is a finding. Of 288 metro-year-indicator values, 51 were not reported and 14 are implausible (for example negative cash receipts). Collection rates cannot be calculated at all for Nelson Mandela Bay and Tshwane, and only once for eThekwini.

All numbers below come from [reports/metrics_snapshot.md](../reports/metrics_snapshot.md), which `make report` regenerates from the API.

## Why this matters

The metros are home to about 40% of South Africans and together spent about R326 billion on operations in FY2024. When a metro does not collect what it bills, it cannot pay Eskom and water boards on time, maintain networks or fund the capital programme. That shows up for residents as outages, water losses and potholes. When capital budgets go unspent, infrastructure that was planned and funded does not get built. Irregular expenditure is a signal that procurement controls are not working, even where no money was stolen.

## 1. Spending

| Metro | Operating budget spent (median) | Capital budget spent (median) | Years overspending the operating budget |
| --- | --- | --- | --- |
| Ekurhuleni | 100.4% | 99.1% | 3 of 6 |
| Johannesburg | 97.0% | 96.8% | 2 of 5 |
| Cape Town | 96.8% | 72.1% | 0 of 6 |
| Buffalo City | 110.1% | 86.8% | 6 of 6 |
| eThekwini | 103.2% | 72.4% | 6 of 6 |
| Mangaung | 117.0% | 60.6% | 6 of 6 |
| Nelson Mandela Bay | 99.6% | 78.2% (2 usable years) | 2 of 5 |
| Tshwane | 102.9% | 37.5% (2 usable years) | 4 of 4 |

What I take from this:

- Ekurhuleni is the only metro that hits the capital norm year after year.
- Cape Town is the most disciplined on operating spending (never over budget) but has spent between 56% and 88% of its capital budget every year. Because its budget is large, that adds up to the most unspent capital in rand of any metro (about R13 billion over the six years).
- Tshwane's capital spending fell to well under half its budget in FY2024 and FY2025, while its debtor book grew by almost 80% between FY2023 and FY2025.
- Mangaung overspends its operating budget by 12% to 29% every year. Part of the overspend is debt impairment (a provision for bills it does not expect to collect), so this is linked to the collection problem below.

Employee costs are between 19% and 35% of operating spending for every metro, within or just below the 25% to 40% norm, so salaries are not the main pressure point in this data.

## 2. Irregular expenditure

| Metro | Median share of operating spending | Rand, all usable years |
| --- | --- | --- |
| Tshwane | 6.7% | R12.7 billion |
| Nelson Mandela Bay | 11.2% | R7.5 billion |
| eThekwini | 2.9% | R7.4 billion |
| Johannesburg | 1.7% | R6.3 billion |
| Buffalo City | 8.0% | R3.6 billion |
| Mangaung | 2.4% | R2.5 billion |
| Cape Town | 1.1% | R2.1 billion |
| Ekurhuleni | 0.4% | R0.9 billion |

- Nelson Mandela Bay is the clearest case of a persistent problem: roughly one rand in every ten of operating spending was irregular in each of the five years.
- Tshwane discloses the most in rand, about R2.4 billion in FY2024 alone.
- Buffalo City reported R6.5 billion for FY2022, 71% of its operating spending that year. That is almost certainly a cumulative balance rather than spending incurred in one year, so I left it out of the totals. Its later years (19% and 12%) are still the highest share of any metro.
- FY2025 figures were not published yet when I pulled the data.

## 3. Revenue collection

| Metro | Collection rate (median) | Debtor days (median) | Debtors, latest year |
| --- | --- | --- | --- |
| Cape Town | 100.2% | 89 | R8.7 billion (FY2025) |
| Johannesburg | 92.8% (FY2020 and FY2021 only) | 220 | R57.4 billion (FY2024, June return) |
| Ekurhuleni | 91.9% | 261 | R32.3 billion (FY2025) |
| Buffalo City | 75.3% | 419 | R9.1 billion (FY2025) |
| Mangaung | 70.4% | 526 | R12.4 billion (FY2025) |
| eThekwini | 63.3% (one usable year) | 275 | R32.0 billion (FY2024, June return) |
| Nelson Mandela Bay | not usable | 442 | R20.4 billion (FY2025) |
| Tshwane | not usable | 240 | R30.3 billion (FY2025) |

- No metro meets the 30-day debtor norm. My figure uses gross debtors, so it is stricter than the norm (which nets off the bad-debt provision), but even Cape Town's 89 days is three times the norm.
- Debt is growing faster than billing at Nelson Mandela Bay, Tshwane (R16.9 billion to R30.3 billion between FY2023 and FY2025), Buffalo City and Mangaung. That pattern means a growing share of each year's bills is never paid.
- Johannesburg's debtor figures are inconsistent between sources: R7.7 billion in the audited FY2021 return but R48 billion in the FY2023 June return. The API does not say which is right, so I treat Johannesburg's debtor days as uncertain.

## 4. Data quality

The audited returns on the Municipal Money API have obvious errors that would mislead anyone who charts them directly:

- Cash receipts from ratepayers are a fraction of billing for eThekwini (0% to 26% in FY2022 to FY2024), negative or far too low for Nelson Mandela Bay (FY2023 to FY2025), and either 0% or 200% of billing for Tshwane (FY2024 and FY2025). Those collection rates are meaningless.
- Audited capital spending is 15 to 19 times the budget for Nelson Mandela Bay (FY2020 to FY2023), 19 times for eThekwini (FY2025) and 5 times for Tshwane (FY2023).
- Johannesburg has no audited income statement for FY2025 and Tshwane none for FY2021 and FY2022.

I handle this by giving every indicator a plausible range, flagging values outside it, and leaving them out of medians and charts while still listing them on the dashboard's data-quality tab.

## What I would ask, as a policy analyst

- For Treasury: the mSCOA returns pass through validation, yet negative cash receipts and capex at 19 times the budget still reach the public API. Simple range checks like the ones in this project would catch them at submission.
- For Buffalo City, Mangaung and Nelson Mandela Bay: what share of the debt is owed by households that qualify as indigent, and by government departments? The aged-debtor data has a customer-group breakdown that could answer this as a next step.
- For Tshwane, Mangaung and Cape Town: is capital underspending caused by procurement delays, project readiness or cash shortages? The answer differs, and only the first two are fixable with planning.
- For Nelson Mandela Bay and Tshwane: what consequence management (MFMA section 32) followed the irregular expenditure, and how much was condoned or recovered?

## Limitations

- These are the figures metros submitted. I can flag implausible values, but a plausible value can still be wrong (eThekwini's FY2025 collection rate of 63% passes the check but follows three clearly broken years).
- Cash receipts include VAT and payments of old arrears, while billing excludes VAT, so collection rates can exceed 100% and are not a precise measure of current-year collection.
- Debtor days use gross debtors and, where no audited return exists, the June in-year return.
- Irregular expenditure is spending that did not follow the rules, mostly procurement rules. It is not a measure of fraud or theft.
- Six years and eight metros is a small sample. I report medians and describe patterns; I do not claim statistical significance.
