-- First published value against the value known 1, 2 and 3 years later, as the OECD does in its
-- revisions analyses. Comparing periods at the same age means an old period does not look more
-- revised only because it has had longer to change.
--
-- Values are read at the end of the month that many months after the first release, because the
-- OECD dates its editions by month. A period first held from an Internet Archive copy is left
-- out: there are gaps between copies, so the value held a year later can be an older one.
with first_release as (
    select r.series_id, r.period, r.first_value, date_trunc('month', r.first_published_at) as first_month
    from {{ ref('mart_revisions') }} as r
    inner join {{ ref('vintages') }} as v
        on v.series_id = r.series_id and v.period = r.period and v.published_at = r.first_published_at
    where r.first_release_seen and v.vintage_origin <> 'web_archive'
),

latest_release as (
    select series_id, max(published_at) as published_at
    from {{ ref('vintages') }}
    group by series_id
),

compared as (
    select
        f.series_id,
        f.period,
        h.months,
        f.first_value,
        -- list() keeps nulls, so a withdrawn value is not replaced by the one before it.
        list(v.value order by v.published_at)[-1] as later_value
    from first_release as f
    cross join (values (12), (24), (36)) as h (months)
    inner join latest_release as r
        on r.series_id = f.series_id and r.published_at >= f.first_month + to_months(h.months)
    inner join {{ ref('vintages') }} as v
        on v.series_id = f.series_id and v.period = f.period
        and v.published_at < f.first_month + to_months(h.months + 1)
    group by all
)

select * from compared
where first_value is not null and later_value is not null
