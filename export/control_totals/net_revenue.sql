-- Net revenue in GBP, for each year and in total.
--
-- Rule: add up the net amount of every invoice line. Returns are already
-- negative, so they subtract themselves.
--
-- Result: two columns, one row per year, plus one total row where year is null.
--   year, net_revenue_gbp
--
-- Tables: gold.fact_sales (one row per invoice line) and gold.dim_date.
-- They join on date_key.

select
    d.year,
    sum(f.net_amount_gbp) as net_revenue_gbp
from
    gold.fact_sales as f
left join
    gold.dim_date as d
    on f.date_key = d.date_key
group by
    rollup (d.year)
