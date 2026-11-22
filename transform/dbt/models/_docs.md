{% docs cik %}
The SEC Central Index Key of the universe member: the registrant, which for HSBC USA and
Santander Holdings USA is a US intermediate holding company rather than the foreign parent.
{% enddocs %}

{% docs registrant_name %}
The registrant's name as the submissions endpoint gives it, not the `entityName` on company
facts, which names whichever entity published a fact.
{% enddocs %}

{% docs quarter_end %}
The last day of the quarter. A calendar quarter end for almost every member; the fiscal
quarter end for the 17 quarters of Discover and Goldman Sachs that end off the calendar.
{% enddocs %}

{% docs metric_tier %}
The comparability tier the cost of deposits resolves at (specification 3.1): `1` deposit
interest expense over interest-bearing deposits, `2` over total deposits, `3` expense
reconstructed from components, `X` a reconstruction that failed its completeness check.
Null where no cost resolves.
{% enddocs %}

{% docs cycle_name %}
`calibration` for the 2015Q4–2019Q1 tightening cycle and `test` for 2022Q1–2023Q4, as
derived from the federal funds rate in `dim_rate_cycle` (decision 0023).
{% enddocs %}

{% docs provenance %}
How the balance was resolved: `reported` from the concept itself, `summed_components` from
domestic and foreign parts, `derived_residual` as total deposits less the other side.
{% enddocs %}

{% docs rate_fraction %}
The quarterly average of the monthly effective federal funds rate, as a decimal fraction.
{% enddocs %}

{% docs period_end %}
The end of the period a report covers, as EDGAR records it.
{% enddocs %}

{% docs report_type %}
`10-K` or `10-Q`: the report a filing belongs to, whatever its role.
{% enddocs %}

{% docs regulatory_group %}
The regulatory group's key in the pinned table of decision 0035: `HC:` and the holding
company's RSSD ID, or `BANK:` and the certificate of a group of one institution.
{% enddocs %}
