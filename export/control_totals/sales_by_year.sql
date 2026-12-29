-- The other sales metrics, for each year and in total.
--
-- Rules:
--   Gross profit is net revenue minus the cost of the goods sold.
--   Gross margin is gross profit divided by net revenue.
--   Total orders counts sales invoices. A return is not an order.
--   Units sold adds up quantities. Returned units are negative, so they subtract.
--   Return rate is the value of returns divided by sales before returns.
--
-- Margin and return rate are fractions, so 0.12 means 12%.

select
    d.year,
    sum(f.net_amount_usd) as net_revenue_usd,
    sum(f.net_amount_gbp - f.cost_amount_gbp) as gross_profit_gbp,
    sum(f.net_amount_usd - f.cost_amount_usd) as gross_profit_usd,
    sum(f.net_amount_gbp - f.cost_amount_gbp) / nullif(sum(f.net_amount_gbp), 0) as gross_margin,
    count(distinct f.invoice_id) filter (where not f.is_return) as total_orders,
    sum(f.net_amount_usd)
    / nullif(count(distinct f.invoice_id) filter (where not f.is_return), 0)
        as average_order_value_usd,
    sum(f.quantity) as units_sold,
    -sum(case when f.is_return then f.net_amount_gbp else 0 end)
    / nullif(sum(case when f.is_return then 0 else f.net_amount_gbp end), 0) as return_rate
from gold.fact_sales as f
left join gold.dim_date as d
    on f.date_key = d.date_key
group by rollup (d.year)
