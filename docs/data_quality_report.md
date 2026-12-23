# Data Quality Report

## Identified Issues

1. 493 exact duplicate sales rows across regular daily sales files.
2. 150 sales records contain invalid transaction dates in sales_31-31-2026.csv.
3. 250 sales records have missing customer IDs.
4. Duplicate transaction IDs were detected.
5. Invalid quantity values were detected.
6. Invalid unit prices were detected.
7. Invalid discount values were detected.
8. Gross amount mismatches were detected.
9. Net amount mismatches were detected.
10. Unknown product IDs were detected.

## Impact
These issues can affect revenue calculations, customer analytics, inventory accuracy and referential integrity.

## Handling Strategy
Records will be validated during staging. Invalid records will be quarantined with reason codes. Exact duplicates and repeated transaction IDs will be investigated separately to avoid double counting.

Note: Issue counts can overlap and must not be summed to calculate rejected records.
