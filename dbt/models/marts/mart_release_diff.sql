-- What each capture changed. fetched_at identifies the run that saw the change.
with compared as (
    select
        *,
        lag(value) over by_publication as previous_value,
        -- The version this one is compared with. It can be several releases older.
        lag(published_at) over by_publication as previous_published_at,
        row_number() over by_publication as position,
        min(fetched_at) over (partition by series_id) as first_fetched_at
    from {{ ref('vintages') }}
    window by_publication as (partition by series_id, period order by published_at)
)

select
    series_id,
    period,
    previous_value,
    previous_published_at,
    value,
    published_at,
    fetched_at,
    case
        when position = 1 then 'new'
        when value is null then 'withdrawn'
        else 'revised'
    end as change_type,
    -- The first capture of a series is where its record starts, not a change.
    fetched_at = first_fetched_at as is_first_capture
from compared
