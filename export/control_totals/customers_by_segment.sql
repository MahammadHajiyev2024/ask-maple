-- Order and customer metrics for each customer segment and in total.
--
-- The segment is the one the customer had on the day of the sale. A customer who
-- changed segment counts once in each, and only once in the total.

select
    c.segment,
    count(distinct f.invoice_id) filter (where not f.is_return) as total_orders,
    sum(f.net_amount_gbp)
    / nullif(count(distinct f.invoice_id) filter (where not f.is_return), 0)
        as average_order_value_gbp,
    count(distinct c.customer_id) as active_customers
from gold.fact_sales as f
left join gold.dim_customer as c
    on f.customer_key = c.customer_key
group by rollup (c.segment)
