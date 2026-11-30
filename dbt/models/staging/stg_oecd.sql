select series_id, source, period, value, published_at, fetched_at, payload_hash, vintage_origin
from {{ source('capture', 'observations') }}
where source = 'oecd'
