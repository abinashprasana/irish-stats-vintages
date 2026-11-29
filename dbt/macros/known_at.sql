{#
  The as-of query, defined once as a DuckDB table macro and used by the mart, the API and the
  property tests. It is not called `asof` because DuckDB reserves that word for ASOF joins.

  known_at(cutoff) returns, for each series and period, the last value published on or before
  the cutoff. A null value means the figure had been withdrawn by then.
#}
{% macro create_known_at(relation) %}
create or replace macro known_at(cutoff) as table
    select *
    from {{ relation }}
    where published_at <= cutoff
    qualify row_number() over (partition by series_id, period order by published_at desc) = 1
{% endmacro %}
