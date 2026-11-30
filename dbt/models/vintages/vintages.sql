{{ config(post_hook="{{ create_known_at(this) }}") }}

-- One row for each change of value. A value that goes back to an earlier one is a change too.
with observed as (
    select * from {{ ref('stg_cso') }}
    union all
    select * from {{ ref('stg_ecb') }}
    union all
    select * from {{ ref('stg_oecd') }}
),

compared as (
    select
        *,
        lag(value) over by_publication as previous_value,
        row_number() over by_publication as position
    from observed
    window by_publication as (partition by series_id, period order by published_at)
)

select series_id, source, period, value, published_at, fetched_at, payload_hash, vintage_origin
from compared
where position = 1 or value is distinct from previous_value
