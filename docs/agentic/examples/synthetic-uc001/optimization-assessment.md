# UC-001 optimization assessment — unmeasured

The existing Spark window may require a shuffle/sort by customer ID; Gold groups by country. Confirm using `explain("formatted")` and actual stage metrics on representative authorized data. No measured bottleneck, speedup, worker sizing recommendation or cost claim exists. If justified, compare partition settings using the same fixture and materializing action, with replay and reconciliation tests before and after. Keep semantics and worker configuration unchanged until review.
