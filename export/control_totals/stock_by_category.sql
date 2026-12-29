-- Stock now, for each product category and in total.
-- The rule is the same as in stock_by_year.sql.

select
    p.category,
    sum(f.quantity_change) as stock_on_hand,
    sum(f.value_change_gbp) as stock_value_gbp
from gold.fact_stock_movements as f
left join gold.dim_product as p
    on f.product_key = p.product_key
group by rollup (p.category)
