{#
    Keeps the latest result of every data test in `dbt_test_results`, for the data health
    page.

    dbt reports test results to the console and to target/run_results.json, neither of which
    reaches the site. Run at the end of every invocation, this replaces the rows of the
    tests that ran and leaves the rest, so a build of one model refreshes that model's tests
    and the table still holds every test's most recent outcome, each with the run that
    produced it. Rows for tests the project no longer defines are removed, so the table
    describes the current suite.
#}
{% macro record_test_results(results) %}
    {% if execute %}
        {% set tests = [] %}
        {% for result in results if result.node.resource_type == 'test' %}
            {% do tests.append(result) %}
        {% endfor %}
        {% if tests | length > 0 %}
            {% do run_query(
                "create table if not exists " ~ target.schema ~ ".dbt_test_results ("
                ~ "unique_id varchar not null, test_name varchar not null, "
                ~ "status varchar not null, severity varchar not null, failures bigint, "
                ~ "models varchar, message varchar, invocation_id varchar not null, "
                ~ "run_started_at timestamptz not null)"
            ) %}
            {% set ids = [] %}
            {% set rows = [] %}
            {% for result in tests %}
                {% set node = result.node %}
                {% set models = [] %}
                {% for parent in node.depends_on.nodes if parent.startswith('model.') %}
                    {% do models.append(parent.split('.')[-1]) %}
                {% endfor %}
                {% do ids.append("'" ~ node.unique_id ~ "'") %}
                {% do rows.append(
                    "('" ~ node.unique_id ~ "', '" ~ node.name ~ "', '" ~ result.status
                    ~ "', '" ~ (node.config.severity | lower) ~ "', "
                    ~ (result.failures if result.failures is not none else 'null') ~ ", '"
                    ~ (models | sort | join(', ')) ~ "', "
                    ~ ("'" ~ (result.message | replace("'", "''")) ~ "'"
                       if result.message else 'null')
                    ~ ", '" ~ invocation_id ~ "', '" ~ run_started_at ~ "')"
                ) %}
            {% endfor %}
            {% do run_query(
                "delete from " ~ target.schema ~ ".dbt_test_results where unique_id in ("
                ~ ids | join(', ') ~ ")"
            ) %}
            {% do run_query(
                "insert into " ~ target.schema ~ ".dbt_test_results values "
                ~ rows | join(', ')
            ) %}
            {% set defined = [] %}
            {% for node in graph.nodes.values() if node.resource_type == 'test' %}
                {% do defined.append("'" ~ node.unique_id ~ "'") %}
            {% endfor %}
            {% do run_query(
                "delete from " ~ target.schema ~ ".dbt_test_results where unique_id not in ("
                ~ defined | join(', ') ~ ")"
            ) %}
        {% endif %}
    {% endif %}
{% endmacro %}
