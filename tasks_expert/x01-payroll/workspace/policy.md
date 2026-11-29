# Payroll policy (v3, in force since 1 January 2026)

Applies to the monthly pay period. All amounts are EUR.

## 1. Salaried employees
1.1 Pay for the month = annual salary / 12 x FTE.
1.2 An employee who starts during the month is paid for the calendar days from the start date to the end of
    the month (both included): monthly pay x days employed / days in the month.

## 2. Hourly employees
2.1 Hours come from `timesheet.csv` (one row per employee per day worked).
2.2 Hours worked on a public holiday (section 5) are holiday hours. They are paid at 2 x the hourly rate and do
    NOT count towards the overtime threshold.
2.3 All other hours are regular hours. Regular hours up to 160 in the month are paid at the hourly rate.
2.4 Overtime: regular hours above 160 in the month. The first 10 overtime hours are paid at 1.5 x the hourly
    rate; any further overtime hours at 2 x.

## 3. Gross pay and rounding
3.1 Each pay line is rounded to cents (half up) on its own: base pay, overtime at 1.5x, overtime at 2x,
    holiday pay (one line per holiday date). Gross = the sum of the rounded lines.
3.2 For salaried employees the single line is the month's pay from section 1, rounded to cents (half up).

## 4. Deductions
4.1 Pension: 5% of gross, capped at EUR 400.00 per month, rounded to cents (half up). Pension is deducted
    before tax.
4.2 Income tax: taxable pay = gross - pension. Annualise it (x 12), apply the annual bands below, divide the
    annual tax by 12 and round to cents (half up).

| Annual taxable income | Rate on that slice |
|---|---|
| 0 - 12,000 | 0% |
| 12,000 - 40,000 | 20% |
| 40,000 - 100,000 | 35% |
| above 100,000 | 45% |

4.3 Net pay = gross - pension - tax.

## 5. Public holidays (March 2026)
- Friday 6 March 2026
- Tuesday 17 March 2026
