# Smart Canteen Queue Management – Final Project

## Requirements
- Python 3.8 or later
- No third-party packages required

## Run
Keep `main.py` and `canteen_orders.csv` in the same folder, then run:

```bash
python main.py
```

## Implemented menu
1. Add Order
2. View Current Queue
3. Check Order Status
4. Serve Next Order
5. Cancel Order
6. Queue Summary
7. Exit

## Menu and waiting-time estimate
The program provides 13 menu items with predefined preparation-time estimates.
Waiting time is calculated cumulatively using the preparation time and quantity
of each pending order up to the selected queue position. It is an estimate, not
a guaranteed kitchen completion time.

## Experiential Activities 3–7 mapping
- **Activity 3 – Problem Decomposition Workshop:** the program is divided into
  focused functions for separate tasks.
- **Activity 4 – Card Sorting and Efficiency Comparison:** pending orders retain
  their FIFO arrival sequence. This demonstrates ordered queue processing; it
  does not compare multiple sorting algorithms.
- **Activity 5 – Decision Tree Design:** conditional branches validate inputs
  and determine order actions and statuses.
- **Activity 6 – Object Modelling and Class Design:** each order is represented
  by a dictionary of attributes. This implementation does not define custom
  Python classes.
- **Activity 7 – Data Interpretation and Data Storytelling:** queue summary
  counts order statuses and classifies demand as LOW, MODERATE, or HIGH.

These comments explain where the project relates to the activities. They do not
replace any separate activity worksheets or other evidence required by the
instructor.

## Automated tests
Run:

```bash
python -m unittest -v
```

The test file checks selected program behaviours. Also manually run the program
and verify its menu, CSV persistence, and displayed outputs before submission.
