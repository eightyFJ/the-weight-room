# Incident INC-4471: purchase events dropped

Between **2026-03-04 and 2026-03-06 (both days included)** the purchase tracker for variant B did not fire
for users in the **EU** region, so those sessions show `converted = 0` whatever really happened.

Resolution for analysis: discard **all** sessions from region EU on those three days, for **both** variants,
so the comparison stays like-for-like. Sessions from other regions and other days are fine.
