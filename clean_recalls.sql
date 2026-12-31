-- Clean and standardize openFDA Drug Enforcement records
DROP TABLE IF EXISTS cleaned_recalls;

CREATE TABLE cleaned_recalls AS
WITH deduplicated AS (
    SELECT DISTINCT
        TRIM(recall_number) AS recall_number,
        TRIM(classification) AS classification,
        TRIM(status) AS status,
        UPPER(TRIM(REPLACE(REPLACE(recalling_firm, ',', ''), '.', ''))) AS recalling_firm_clean,
        UPPER(TRIM(state)) AS state,
        UPPER(TRIM(country)) AS country,
        TRIM(voluntary_mandated) AS voluntary_mandated,
        -- Format YYYYMMDD strings into standard YYYY-MM-DD dates
        SUBSTR(report_date, 1, 4) || '-' || SUBSTR(report_date, 5, 2) || '-' || SUBSTR(report_date, 7, 2) AS report_date_iso,
        SUBSTR(recall_initiation_date, 1, 4) || '-' || SUBSTR(recall_initiation_date, 5, 2) || '-' || SUBSTR(recall_initiation_date, 7, 2) AS initiation_date_iso,
        CAST(SUBSTR(recall_initiation_date, 1, 4) AS INTEGER) AS initiation_year,
        TRIM(reason_for_recall) AS reason_for_recall,
        TRIM(product_description) AS product_description,
        NULLIF(TRIM(generic_name), '') AS generic_name,
        NULLIF(TRIM(brand_name), '') AS brand_name,
        NULLIF(TRIM(product_ndc), '') AS product_ndc
    FROM raw_recalls
    WHERE recall_number IS NOT NULL
      AND LENGTH(recall_initiation_date) = 8
      AND LENGTH(report_date) = 8
)
SELECT
    recall_number,
    classification,
    status,
    recalling_firm_clean,
    state,
    country,
    voluntary_mandated,
    initiation_date_iso,
    report_date_iso,
    initiation_year,
    -- Calculate reporting lag in days between manufacturer initiation and FDA report
    CAST(JULIANDAY(report_date_iso) - JULIANDAY(initiation_date_iso) AS INTEGER) AS reporting_lag_days,
    -- Flag whether the product has an indexed National Drug Code (NDC)
    CASE 
        WHEN product_ndc IS NOT NULL THEN 1 
        ELSE 0 
    END AS has_ndc,
    -- Categorize free-text recall reasons into clinical/operational buckets
    CASE
        WHEN LOWER(reason_for_recall) LIKE '%steril%' OR LOWER(reason_for_recall) LIKE '%microbial%' OR LOWER(reason_for_recall) LIKE '%contaminat%' OR LOWER(reason_for_recall) LIKE '%particulate%' THEN 'Contamination / Sterility'
        WHEN LOWER(reason_for_recall) LIKE '%label%' OR LOWER(reason_for_recall) LIKE '%packag%' OR LOWER(reason_for_recall) LIKE '%misbrand%' OR LOWER(reason_for_recall) LIKE '%insert%' THEN 'Labeling / Packaging Error'
        WHEN LOWER(reason_for_recall) LIKE '%poten%' OR LOWER(reason_for_recall) LIKE '%dissolution%' OR LOWER(reason_for_recall) LIKE '%impurity%' OR LOWER(reason_for_recall) LIKE '%degrad%' THEN 'Potency / Impurity / Stability'
        WHEN LOWER(reason_for_recall) LIKE '%cgmp%' OR LOWER(reason_for_recall) LIKE '%good manufacturing%' THEN 'cGMP Deviations'
        ELSE 'Other / Quality Defect'
    END AS recall_category,
    reason_for_recall,
    generic_name,
    brand_name,
    product_ndc
FROM deduplicated
WHERE JULIANDAY(report_date_iso) >= JULIANDAY(initiation_date_iso);
