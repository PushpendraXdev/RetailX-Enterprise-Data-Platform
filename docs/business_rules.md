# Business Rules

1. Raw source files must remain immutable.
2. Every source record must be accounted for as accepted, rejected or duplicate-quarantined.
3. Sales transaction date must be valid.
4. Quantity must be positive.
5. Unit price must be non-negative.
6. Discount must be within the permitted business range.
7. Customer, product and store references must be validated.
8. Missing customer references must follow the documented unknown-member policy.
9. Gross and net amounts must reconcile with the business calculation.
10. Product updates effective from 16 October 2026 must preserve historical product attributes using SCD Type 2.
11. Pipeline execution must be rerunnable and idempotent.
