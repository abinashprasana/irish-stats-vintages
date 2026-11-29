-- Fails if a series has two values for one period with the same publication time.
select series_id, period, published_at, count(*) as copies
from {{ ref('vintages') }}
group by series_id, period, published_at
having count(*) > 1
