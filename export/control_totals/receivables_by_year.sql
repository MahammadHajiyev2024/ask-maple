-- Money customers still owe, by the year it is due and in total.
--
-- Rules:
--   Accounts receivable adds up unpaid invoice amounts, including VAT. Refunds not yet
--   paid out are negative, so they subtract.
--   Overdue share is the overdue part of the unpaid invoices, leaving refunds out. It is a
--   fraction, so 0.4 means 40%.
--   An invoice is overdue if it was due before the last sale date. The pipeline's own
--   is_overdue column isn't used, because it depends on the day dbt last ran.

with last_sale as (
    select max(date_key) as date_key
    from gold.fact_sales
)

select
    d.year,
    sum(f.outstanding_amount_gbp) as accounts_receivable_gbp,
    sum(f.outstanding_amount_usd) as accounts_receivable_usd,
    sum(
        case
            when f.outstanding_amount_gbp > 0 and f.due_date_key < l.date_key
                then f.outstanding_amount_gbp
            else 0
        end
    )
    / nullif(sum(greatest(f.outstanding_amount_gbp, 0)), 0) as overdue_share
from gold.fact_receivables as f
cross join last_sale as l
left join gold.dim_date as d
    on f.due_date_key = d.date_key
group by rollup (d.year)
