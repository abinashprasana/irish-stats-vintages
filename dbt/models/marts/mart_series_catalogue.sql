with seen as (
    select
        series_id,
        min(fetched_at) as first_seen,
        max(fetched_at) as last_changed,
        min(period) as first_period,
        max(period) as last_period,
        count(*) as vintage_count,
        bool_or(vintage_origin = 'source_history') as has_source_history,
        min(published_at) filter (where vintage_origin = 'web_archive') as archived_since
    from {{ source('capture', 'observations') }}
    group by series_id
)

select
    s.series_id,
    s.source,
    s.code,
    s.title,
    s.unit,
    s.frequency,
    s.status,
    s.replaced_by,
    s.why,
    v.first_seen,
    s.last_seen,
    v.last_changed,
    v.first_period,
    v.last_period,
    coalesce(v.vintage_count, 0) as vintage_count,
    case
        when v.has_source_history then 'source_history'
        when v.archived_since is not null
            then 'archived_since: ' || strftime(v.archived_since, '%Y-%m-%d')
        when v.first_seen is not null
            then 'observed_since: ' || strftime(v.first_seen, '%Y-%m-%d')
    end as data_status
from {{ source('capture', 'series') }} as s
left join seen as v using (series_id)
