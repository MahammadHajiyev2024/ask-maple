-- Money customers still owe, by the year it is due and in total.
--
-- Rules: accounts receivable adds up unpaid invoice amounts, including VAT.
-- Overdue share is the part of it past its due date. It is a fraction, so 0.4 means 40%.

select
    d.year,
    sum(f.outstanding_amount_gbp) as accounts_receivable_gbp,
    sum(f.outstanding_amount_usd) as accounts_receivable_usd,
    sum(case when f.is_overdue then f.outstanding_amount_gbp else 0 end)
    / nullif(sum(f.outstanding_amount_gbp), 0) as overdue_share
from gold.fact_receivables as f
left join gold.dim_date as d
    on f.due_date_key = d.date_key
group by rollup (d.year)
