# Expense audit policy: red-flag rules

Amounts are in EUR. "Limit" means the claiming employee's `approval_limit` from `employees.csv`.
Dates are calendar dates. Apply every rule to every claim independently.

## SPLIT: split claims to stay under the limit
Take the claims of one employee to one vendor, sorted by date (then `claim_id`). Two consecutive claims in
that order are *linked* when their dates are at most 2 days apart. A *cluster* is a maximal run of linked
claims. Flag every claim of a cluster when the cluster has at least 2 claims, **every** claim in it is below
the limit, and the cluster's total is **above** the limit.

## DUP_RECEIPT: one receipt, several employees
Flag every claim whose `receipt_hash` also appears on a claim by a **different** employee. (The same employee
submitting the same receipt twice is a separate process and is not this rule.) Empty receipt hashes never
match anything.

## WEEKEND: weekend spending outside travel
Flag claims dated on a Saturday or Sunday whose category is not `travel` or `lodging`, unless the claim has a
`trip_id`.

## BANK_CHANGE: large payment soon after a bank change
Flag claims of 1,000.00 or more to a vendor whose bank details changed **before** the claim date and at most
14 days before it (change date < claim date <= change date + 14 days). Any change for that vendor counts.

## ROUND_UNDER_LIMIT: round amount just under the limit
Flag claims whose amount is a whole multiple of 10.00 and is at least 95% of the limit but below the limit.

## ON_LEAVE: claims dated during approved leave
Flag claims dated within one of the employee's leave periods (`start` and `end` both included), except
category `subscription`, which is billed automatically.
