-- What each capture changed. fetched_at identifies the run that saw the change.
with compared as (
    select
        *,
        lag(value) over by_publication as previous_value,
        -- The version this one is compared with. It can be several releases older.
        lag(published_at) over by_publication as previous_published_at,
        row_number() over by_publication as position,
        -- Same rule as mart_revisions: a release's newest period is the one it first publishes.
        max(period) over (partition by series_id, published_at) as newest_period,
        min(fetched_at) over (partition by series_id) as first_fetched_at,
        min(fetched_at) filter (where vintage_origin <> 'web_archive')
            over (partition by series_id) as first_daily_fetch
    from {{ ref('vintages') }}
    window by_publication as (partition by series_id, period order by published_at)
)

select
    c.series_id,
    period,
    previous_value,
    previous_published_at,
    value,
    published_at,
    fetched_at,
    case
        when position = 1 and period = newest_period then 'new'
        -- Seen for the first time, but published in an earlier release that no copy here holds.
        when position = 1 then 'first_held'
        when value is null then 'withdrawn'
        else 'revised'
    end as change_type,
    -- The first capture of a series is where its record starts, not a change.
    fetched_at = first_fetched_at as is_first_capture,
    -- False for an archived copy, and for the first daily capture that is compared with one.
    coalesce(fetched_at > first_daily_fetch, false) as seen_by_daily_capture,
    -- The source rounds what growth is computed from, so a step this small may be only that.
    coalesce(s.rounding > 0 and abs(value - previous_value) <= s.rounding + 1e-9, false)
        as within_rounding
from compared as c
inner join {{ source('capture', 'series') }} as s using (series_id)
