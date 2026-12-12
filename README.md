# FinTrack — Personal Budget & Expense Tracker

FinTrack is a command-line personal finance application built in Python. 
It reads a user's transaction history from a  file, categorizes spending, tracks budgets per category, reconciles refunds against purchases, and produces  reports, and allows for saving and loading

The program manually parses text files using string methods  and demonstrates this class's core computer science concepts such as  two-dimensional lists, dictionary mapping, the two-pointer technique, and recursive binary search.

---

## Setup & How to Run

**Requirements:** 
- Python 3.8 or higher.
- No external libraries are required.

**Instructions:**
1. Clone or download this repository to your local machine.
2. Ensure that the starting data file (`transactions.txt`) is in the exact same directory as the main Python file.
3. Open a terminal or command prompt in that directory.
4. Run the application:
   ```bash
   python FinalProject.py (or if it is renamed by the user use that name) 
   
5. Follow the on-screen numbered menu to interact with the program.
 
 Command List
1. Load transactions from file:  reads the file, and parses each line into a Transaction object.
2. View all transactions: Prints every loaded transaction.
3. Add a new transaction: Prompts for date, description, category, and amount. 
4. Category summary: Uses a dictionary to calculate the total spent per category and flags any category that exceeds its budget 
5. Monthly spending matrix: Builds and prints a 2D list where rows are categories and columns are the 12 months (Jan-Dec).
6. Set a budget limit: Allows the user to input a category and a monthly limit, saving it to the budget_limits dictionary.
7. Find refund/purchase matches: Sorts transactions by amount and uses the two-pointer technique to find the transactions and refunds that match.
8. Search for a transaction by date: Sorts transactions by date and finds and display all transactions from a specific date.
9. Export report to file: Exports a  text file.
10. Save session: Saves the current state to a  text file.
11. Load session: Restores the state from a previously saved  file.
12. Quits: Exits the program. 
 

---

 
Known Issues / Limitations
- Date Format: The program expects dates to be strictly formatted as MM/DD/YYYY. (Other formats may cause sorting or binary search errors)
- Commas in Descriptions: Because the data file is parsed by splitting on commas, a description containing a comma (ex. "Target, Inc.") will break the parsing logic.
- It is assumed the data file is somewhat clean/correctly written, if anything is manually typed into the wrong section or is formatted in a way the program does not expect, the program may crash (as it was not designed for this)
- Within the 2 pointer matching section it will not match refunds that add together to be one price (ex. if you pay $30  but get 3x $10 refunds it will not be properly matched)
- Refunds will also only be matched to within 0.01, so refunds that are off by a penny will not be matched.  
-  program does not prevent user from entering blank or otherwise nonsensical description or category, the same thing applies to dates as well (ex. one could theoretically enter 99/99/9999) 
- If you load a session from a saved file that has a blank line would cause an IndexError and crash the load.
- Option 8 will crash if something that is not formatted properly is entered, it is suggested to not do this 
- Option 5 will crash if an incorrectly formatted date is in the file.
- Category matching  was attempted to be added to the Two-pointer refund matching, but it could not be implemented correctly before the deadline, the only way it got close (still couldn't get it completely working) was to use nested loops (which the directions say not to use) 
    
 
