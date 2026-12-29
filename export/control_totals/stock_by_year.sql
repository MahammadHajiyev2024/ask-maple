-- Stock at the end of each year, and stock now as the total.
--
-- Rule: stock on hand is every movement in and out so far, added up. That means a
-- year's figure includes the years before it, so the years must not be added together.

with changes as (
    select
        d.year,
        sum(f.quantity_change) as quantity_change,
        sum(f.value_change_gbp) as value_change_gbp,
        sum(f.value_change_usd) as value_change_usd
    from gold.fact_stock_movements as f
    left join gold.dim_date as d
        on f.date_key = d.date_key
    group by d.year
)

select
    year,
    sum(quantity_change) over (order by year) as stock_on_hand,
    sum(value_change_gbp) over (order by year) as stock_value_gbp,
    sum(value_change_usd) over (order by year) as stock_value_usd
from changes
union all
select
    null as year, -- noqa: RF04
    sum(quantity_change) as stock_on_hand,
    sum(value_change_gbp) as stock_value_gbp,
    sum(value_change_usd) as stock_value_usd
from changes
