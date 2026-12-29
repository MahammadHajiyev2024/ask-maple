-- Average order value in GBP, for each year and in total.
--
-- Rule: net revenue divided by the number of sales invoices. Returns still
-- lower the revenue, but a return is not an order, so it isn't counted.
--
-- Result: two columns, one row per year, plus one total row where year is null.
--   year, average_order_value_gbp
--
-- Tables: gold.fact_sales (one row per invoice line, is_return marks returns)
-- and gold.dim_date (join on date_key).

select
    d.year,
    sum(f.net_amount_gbp)
    / count(distinct f.invoice_id) filter (where not f.is_return) as average_order_value_gbp
from gold.fact_sales as f
left join gold.dim_date as d
    on f.date_key = d.date_key
group by rollup (d.year)
