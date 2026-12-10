# Synthetic UC-001 scope (reference, not approval)

Objective: publish unique valid customer counts per country using the existing CSV fixture.

1. Trim IDs; reject null or blank IDs.
2. Normalize emails (trim/lowercase); reject basic syntactically invalid email.
3. Normalize country (trim/uppercase); require exactly two ASCII letters (not ISO validation).
4. Parse timestamp in UTC; reject invalid timestamps. Rejection precedence: ID, timestamp, country, email.
5. Keep latest valid customer by timestamp, then email and country ascending; quarantine duplicate versions.
6. Count valid customers by country. Fixture expected: 6 input, 3 clean, 3 rejected, ES=2, UY=1, C001 winner alice.new@example.com.
7. Sequential replay of the same snapshot produces identical logical outputs; no concurrent/atomic publication claim.
