-- Staging: rename columns, label line items and remove double counting.
-- One view per raw extract. Amounts are in rand.

create schema if not exists staging;

-- Statement of financial performance (mSCOA item codes).
-- The per-item amounts add up exactly to the API's own totals (2900 revenue, 4400 spending),
-- and those total lines are missing before 2023, so we group the items ourselves.
create or replace view staging.income_expenditure as
select
    demarcation_code as metro_code,
    financial_year_end_year as financial_year,
    amount_type_code as amount_type,
    item_code,
    item_label,
    amount,
    case
        when item_code in ('0200', '1800') then 'property_rates'
        when item_code between '0300' and '0600' then 'service_charges'
        when item_code between '0700' and '2800' then 'other_revenue'
        when item_code between '3000' and '4300' then 'operating_expenditure'
        else 'subtotal'
    end as line_group
from raw.income_expenditure;

-- Capital spending: new assets, renewals and upgrades. Depreciation and repairs are
-- reported in the same cube but are not capital spending, so they are left out.
create or replace view staging.capital_expenditure as
select
    demarcation_code as metro_code,
    financial_year_end_year as financial_year,
    amount_type_code as amount_type,
    sum(amount) as capex
from raw.capital
where capital_type_code in ('NEW', 'RENEWAL', 'UPGRADING')
group by all;

-- Cash actually received from ratepayers for property rates and service charges.
create or replace view staging.cash_from_ratepayers as
select
    demarcation_code as metro_code,
    financial_year_end_year as financial_year,
    sum(amount) as cash_from_ratepayers
from raw.cash_flow
where amount_type_code = 'AUDA'
  and item_code in ('0120', '0130')
group by all;

-- Irregular, fruitless and wasteful, and unauthorised expenditure, one column each.
create or replace view staging.uifw_expenditure as
select
    demarcation_code as metro_code,
    financial_year_end_year as financial_year,
    sum(amount) filter (where item_code = 'irregular') as irregular,
    sum(amount) filter (where item_code = 'fruitless') as fruitless_wasteful,
    sum(amount) filter (where item_code = 'unauthorised') as unauthorised
from raw.uifw_expenditure
group by all;

-- Debtors at year end. The cube repeats the total once per customer group, so we keep
-- only the overall row (empty customer group). We prefer the audited return and fall
-- back to the June in-year return when a metro has no audited figure for the year.
create or replace view staging.debtors_year_end as
with candidates as (
    select
        demarcation_code as metro_code,
        financial_year_end_year as financial_year,
        case when amount_type_code = 'AUDA' then 'audited' else 'june_return' end as source,
        total_amount as debtors_total,
        l120_amount + l150_amount + l180_amount + l1_amount + g1_amount as debtors_over_90_days
    from raw.aged_debtors
    where coalesce(customer_group_code, '') = ''
      and (
          (amount_type_code = 'AUDA' and period_length_length = 'year')
          or (amount_type_code = 'ACT' and period_length_length = 'month')
      )
)
select * exclude (rank_by_source)
from (
    select
        *,
        row_number() over (
            partition by metro_code, financial_year
            order by case source when 'audited' then 1 else 2 end
        ) as rank_by_source
    from candidates
)
where rank_by_source = 1;

-- Auditor-General opinion per metro and year.
create or replace view staging.audit_opinions as
select
    demarcation_code as metro_code,
    financial_year_end_year as financial_year,
    opinion_code,
    opinion_label
from raw.audit_opinions;
