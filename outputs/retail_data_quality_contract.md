
# RETAIL DATA QUALITY CONTRACT

## 1. Purpose

This contract defines the expected structure, validity rules,
and quality requirements for the retail orders dataset.

It establishes consistent standards for data validation,
cleaning, reporting, and KPI calculations.

## 2. Dataset Overview

- Dataset: Retail Orders
- Original records: 12
- Records after exact duplicate removal: 11
- Original columns: 9
- Primary identifier: order_id

## 3. Field-Level Data Quality Rules

| Field | Expected Type | Validation Rule |
|---|---|---|
| order_id | String | Required and unique |
| order_date | Date | Required ISO date between 2025-01-01 and the current date |
| customer_segment | Category | Student, Fresher, or Professional after normalization |
| city | String | Required, non-empty text |
| category | Category | Learning Kit, Course Access, or Mentor Session |
| quantity | Integer | Whole number greater than zero |
| unit_price | Decimal | Non-negative INR amount |
| discount_pct | Decimal | Between 0 and 100; missing values require justification before treating as zero |
| payment_status | Category | Paid, Pending, Failed, or Refunded after normalization |

## 4. General Validation Requirements

### Completeness
- Required fields must not contain unexplained missing values.
- Missing values must be identified and documented.
- Placeholder values must not be mistaken for verified information.

### Uniqueness
- Each order_id must identify exactly one order.
- Exact duplicate records must be investigated and handled.

### Validity
- Dates must be valid and follow the required date range.
- Numeric fields must satisfy their defined constraints.
- Categorical fields must match the permitted values after normalization.

### Consistency
- Text values must be standardized.
- Data types must be consistent with the field definitions.
- KPI calculations must use clearly defined eligibility criteria.

## 5. Known Data Quality Exceptions

| Record | Field | Issue | Treatment |
|---|---|---|---|
| RT-1004 | Entire record | Exact duplicate | Duplicate removed |
| RT-1005 | city | Missing value | Replaced with Unknown placeholder |
| RT-1006 | order_date | Invalid date | Converted to missing value |
| RT-1006 | quantity | Negative quantity (-1) | Converted to missing value |
| RT-1002 | order_date | Ambiguous original date | Parsed as 2026-01-03; requires source confirmation |
| RT-1003 | discount_pct | Missing discount | Preserved as missing |
| RT-1007 | discount_pct | Invalid discount (105%) | Preserved and excluded from valid discount calculations |
| RT-1011 | order_date | Missing date | Preserved as missing |

## 6. KPI Calculation Controls

- Gross sales require valid quantity and unit price.
- Discount calculations require a valid discount percentage.
- Net sales require valid gross sales and a valid discount percentage.
- Paid revenue includes only Paid orders with calculable net sales.
- Average Order Value (Paid) uses the number of eligible Paid orders as its denominator.
- Missing or invalid values must not silently be converted to zero.
- KPI reports must disclose the number of records included in each calculation.

## 7. Current Data Quality Assessment

The cleaned dataset contains 11 records.

Current KPI calculation coverage:

- Total records: 11
- Records with valid gross sales: 10
- Records with valid discounts: 9
- Records with calculable net sales: 8
- Paid records with calculable net sales: 5

These coverage figures describe the current dataset and are not universal acceptance thresholds.

## 8. Issue Management

1. Identify and isolate invalid or missing values.
2. Preserve the original raw dataset.
3. Apply documented transformations to a working copy.
4. Avoid inventing replacement values without justification.
5. Flag unresolved issues for source verification.
6. Recalculate affected KPIs after any data correction.

## 9. Acceptance Principles

The dataset may be used for exploratory analysis and
appropriately qualified KPI reporting.

However, unresolved data quality issues must be disclosed.
Records with invalid or missing inputs must be excluded
from affected calculations rather than silently treated
as valid.

## 10. Document Control

Document: Retail Data Quality Contract
Version: 1.0
Status: Initial assessment
