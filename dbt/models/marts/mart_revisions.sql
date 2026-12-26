-- First published value against the latest, for each series and period.
--
-- first_release_seen guards the revision statistics. A period's first value on record is its
-- first release only if that period was the newest one in the release that first shows it:
-- each release adds a new period, so the newest is new, while older periods in it may already
-- have been revised before we, an archived copy or the oldest edition saw them. This one rule
-- covers daily captures, Internet Archive copies and OECD editions alike.
with release_newest as (
    select series_id, published_at, max(period) as newest_period
    from {{ ref('vintages') }}
    group by series_id, published_at
),

latest_release as (
    select series_id, max(published_at) as published_at
    from {{ ref('vintages') }}
    group by series_id
),

per_period as (
    select
        series_id,
        period,
        count(*) as vintage_count,
        min(published_at) as first_published_at,
        max(published_at) as latest_published_at,
        -- list() keeps nulls, where first() and arg_max() would skip a withdrawn value.
        list(value order by published_at) as history
    from {{ ref('vintages') }}
    group by series_id, period
)

select
    p.series_id,
    p.period,
    p.vintage_count,
    p.first_published_at,
    p.latest_published_at,
    p.history[1] as first_value,
    p.history[-1] as latest_value,
    p.history[-1] - p.history[1] as absolute_change,
    (p.history[-1] - p.history[1]) / nullif(abs(p.history[1]), 0) as relative_change,
    p.period = n.newest_period as first_release_seen,
    -- A period that only appears in the newest release has had no chance to be revised.
    p.first_published_at < r.published_at as had_later_release,
    -- Revised, but by no more than the source's own rounding could explain.
    coalesce(
        p.vintage_count > 1 and s.rounding > 0
        and abs(p.history[-1] - p.history[1]) <= s.rounding + 1e-9,
        false
    ) as within_rounding
from per_period as p
inner join release_newest as n
    on n.series_id = p.series_id and n.published_at = p.first_published_at
inner join latest_release as r on r.series_id = p.series_id
inner join {{ source('capture', 'series') }} as s on s.series_id = p.series_id
