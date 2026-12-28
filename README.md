# Sales Data Report

This is the third project for my Python internship. It reads sales data from a
CSV file, leaves out the bad rows and makes a summary report.

## What is in the report

- Total sales, units sold, and the average, highest and lowest order
- Sales by category and by month
- Top 5 products
- Every skipped row, with its line number and what was wrong

A row is skipped if a value is missing, the date or a number is wrong, or the
order ID is repeated.

## Run it

You only need Python 3.8 or above.

```
python report.py
```

It prints the report and saves it as `report.txt`. To use your own file:

```
python report.py my_data.csv
```

The file needs these columns: `order_id`, `date` (YYYY-MM-DD), `product`,
`category`, `quantity`, `price`.

## Sample data

`sales.csv` is made-up data. I left some wrong rows in it on purpose, to show
that the program skips them and does not crash.

## Web page

`index.html` makes the same report in the browser. It uses Pyodide to run
`report.py`.
