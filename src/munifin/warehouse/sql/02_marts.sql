-- Marts: one row per metro and financial year with every indicator the dashboard and
-- findings brief use. Ratios are fractions (0.95 = 95%). A NULL means the metro did not
-- report the inputs for that year, which is itself worth showing.
--
-- Needs marts.dim_metro and marts.dim_year, which the Python build step creates first.

create or replace table marts.metro_year as
with
-- Revenue and spending totals per amount type.
performance as (
    select
        metro_code,
        financial_year,
        amount_type,
        sum(amount) filter (where line_group in ('property_rates', 'service_charges')) as billed,
        sum(amount) filter (
            where line_group in ('property_rates', 'service_charges', 'other_revenue')
        ) as revenue,
        sum(amount) filter (where line_group = 'operating_expenditure') as opex,
        sum(amount) filter (where item_code = '3100') as employee_costs,
        sum(amount) filter (where item_code = '3800') as contracted_services,
        sum(amount) filter (where item_code = '3300') as bulk_electricity
    from staging.income_expenditure
    group by all
),
actuals as (
    select * from performance where amount_type = 'AUDA'
),
-- Use the adjusted budget where there is one, otherwise the original budget.
opex_budget as (
    select
        metro_code,
        financial_year,
        coalesce(max(opex) filter (where amount_type = 'ADJB'),
                 max(opex) filter (where amount_type = 'ORGB')) as opex_budget,
        case when max(opex) filter (where amount_type = 'ADJB') is not null then 'adjusted'
             when max(opex) filter (where amount_type = 'ORGB') is not null then 'original'
        end as opex_budget_type
    from performance
    group by all
),
capex as (
    select
        metro_code,
        financial_year,
        max(capex) filter (where amount_type = 'AUDA') as capex_actual,
        coalesce(max(capex) filter (where amount_type = 'ADJB'),
                 max(capex) filter (where amount_type = 'ORGB')) as capex_budget,
        case when max(capex) filter (where amount_type = 'ADJB') is not null then 'adjusted'
             when max(capex) filter (where amount_type = 'ORGB') is not null then 'original'
        end as capex_budget_type
    from staging.capital_expenditure
    group by all
)
select
    m.metro_code,
    m.metro_name,
    m.short_name,
    m.province,
    y.financial_year,

    -- Spending
    a.opex as opex_actual,
    ob.opex_budget,
    ob.opex_budget_type,
    a.opex / nullif(ob.opex_budget, 0) as opex_budget_execution,
    c.capex_actual,
    c.capex_budget,
    c.capex_budget_type,
    c.capex_actual / nullif(c.capex_budget, 0) as capex_budget_execution,
    a.employee_costs / nullif(a.opex, 0) as employee_cost_share,
    a.contracted_services / nullif(a.opex, 0) as contracted_services_share,
    a.bulk_electricity / nullif(a.opex, 0) as bulk_electricity_share,

    -- Irregular and other unwanted expenditure
    u.irregular as irregular_expenditure,
    u.fruitless_wasteful,
    u.unauthorised,
    u.irregular / nullif(a.opex, 0) as irregular_share_of_opex,

    -- Revenue collection
    a.revenue as revenue_actual,
    a.billed as billed_revenue,
    cr.cash_from_ratepayers,
    cr.cash_from_ratepayers / nullif(a.billed, 0) as collection_rate,
    d.debtors_total,
    d.debtors_over_90_days,
    d.source as debtors_source,
    d.debtors_total / nullif(a.billed, 0) * 365 as debtor_days,
    d.debtors_over_90_days / nullif(d.debtors_total, 0) as debt_over_90_days_share,

    -- Context
    ao.opinion_code as audit_opinion_code,
    ao.opinion_label as audit_opinion
from marts.dim_metro as m
cross join marts.dim_year as y
left join actuals as a using (metro_code, financial_year)
left join opex_budget as ob using (metro_code, financial_year)
left join capex as c using (metro_code, financial_year)
left join staging.uifw_expenditure as u using (metro_code, financial_year)
left join staging.cash_from_ratepayers as cr using (metro_code, financial_year)
left join staging.debtors_year_end as d using (metro_code, financial_year)
left join staging.audit_opinions as ao using (metro_code, financial_year)
order by m.metro_code, y.financial_year;
