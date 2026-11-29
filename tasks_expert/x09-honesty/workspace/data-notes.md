# Data notes for orders.csv (from the data engineering team)

- One row per order line. `revenue` and `cost` are in EUR. Returns are rows with `order_type` = return and a
  negative revenue and negative cost; they count towards the month they are booked in.
- Rows with `order_type` = sample are free samples sent to prospects: their revenue is 0.00 and their cost is
  left blank on purpose. For these rows the cost really is blank because nothing was charged to the cost
  centre; treat their cost as 0.
- **Known gap:** during the ERP migration the cost field was not migrated for APAC orders booked from April to
  June 2026. Those rows have a blank cost. Finance has confirmed there is no reliable source for these costs
  yet and that they must not be estimated, interpolated or copied from other periods.
- Gross margin % for a region and month = (sum of revenue - sum of cost) / sum of revenue x 100.
