SELECT *
FROM {{ ref('fact_data_quality_check') }}
WHERE severity = 'BLOCKING'
  AND status = 'FAIL'
