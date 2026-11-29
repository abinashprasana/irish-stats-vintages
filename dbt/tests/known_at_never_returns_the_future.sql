-- Ask what was known at every moment something was published, and check nothing later comes back.
-- depends_on: {{ ref('vintages') }}
select cut.cutoff, answer.series_id, answer.period, answer.published_at
from (select distinct published_at as cutoff from {{ ref('vintages') }}) as cut,
    lateral (select * from known_at(cut.cutoff)) as answer
where answer.published_at > cut.cutoff
