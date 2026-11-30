-- First published value against the latest, for each series and period.
--
-- first_release_seen guards the revision statistics. Everything in a series' first capture had
-- already been published, and perhaps revised, before we looked. Only periods later than the
-- last one in that first capture are first releases we actually saw.
--
-- For a source that supplies its own history, the first look is its oldest edition instead,
-- since every later edition is on record.
with first_capture_rows as (
    select series_id, period
    from {{ ref('vintages') }}
    qualify rank() over (
        partition by series_id
        order by case when vintage_origin = 'source_history' then published_at else fetched_at end
    ) = 1
),

first_capture as (
    select series_id, max(period) as last_period
    from first_capture_rows
    group by series_id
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
    p.period > f.last_period as first_release_seen,
    -- A period that only appears in the newest release has had no chance to be revised.
    p.first_published_at < r.published_at as had_later_release
from per_period as p
inner join first_capture as f using (series_id)
inner join latest_release as r using (series_id)
