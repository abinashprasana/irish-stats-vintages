-- depends_on: {{ ref('vintages') }}
-- Everything known by default. Pass --vars '{as_of: "2026-12-01 23:59:59"}' for an earlier date.
select *
from known_at(timestamp '{{ var("as_of", "9999-12-31") }}')
