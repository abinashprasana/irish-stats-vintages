-- What each capture changed. fetched_at identifies the run that saw the change.
with compared as (
    select
        *,
        lag(value) over by_publication as previous_value,
        row_number() over by_publication as position
    from {{ ref('vintages') }}
    window by_publication as (partition by series_id, period order by published_at)
)

select
    series_id,
    period,
    previous_value,
    value,
    published_at,
    fetched_at,
    case
        when position = 1 then 'new'
        when value is null then 'withdrawn'
        else 'revised'
    end as change_type
from compared
