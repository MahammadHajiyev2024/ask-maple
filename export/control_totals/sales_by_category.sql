-- Sales metrics for each product category and in total.
-- The rules are the same as in net_revenue.sql and sales_by_year.sql.

select
    p.category,
    sum(f.net_amount_gbp) as net_revenue_gbp,
    sum(f.net_amount_gbp - f.cost_amount_gbp) as gross_profit_gbp,
    sum(f.net_amount_gbp - f.cost_amount_gbp) / nullif(sum(f.net_amount_gbp), 0) as gross_margin,
    sum(f.quantity) as units_sold,
    -sum(case when f.is_return then f.net_amount_gbp else 0 end)
    / nullif(sum(case when f.is_return then 0 else f.net_amount_gbp end), 0) as return_rate
from gold.fact_sales as f
left join gold.dim_product as p
    on f.product_key = p.product_key
group by rollup (p.category)
