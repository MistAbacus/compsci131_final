

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"] 



class Transaction:
    """Represents a single financial transaction."""

    def __init__(self, date: str, description: str, category: str, amount: float):
        self.date = date                # "MM/DD/YYYY"
        self.description = description
        self.category = category
        self.amount = amount

    def to_line(self) -> str:
        """Return this transaction formatted back into a data-file line."""
        return f"{self.date},{self.description},{self.category},{self.amount}"

    def __str__(self) -> str:
        return str(self.date) + "  " + self.description + "  " + \
       self.category + "  $" + str(self.amount)


class BudgetTracker:
    """Holds all transactions and budget limits, and performs analysis."""

    def __init__(self):
        self.transactions = []      
        self.budget_limits = {}     

    # ---------- Loading data ----------

    def load_from_file(self, filename: str) -> None:
        with open(filename, "r") as f:
            for raw_line in f:
                line = raw_line.strip()

                # skips blank lines, just incase theres an empty line in the file (although there shoulnt be)
                if not line:
                    continue

                # these line  have the 4 things separated by commas
                parts = line.split(",")
                date, desc, cat, amount_str = parts
                amount = float(amount_str)
                self.add_transaction(date, desc, cat, amount)

    def add_transaction(self, date: str, description: str, category: str, amount: float) -> None:
        """Create and store a new Transaction."""
        self.transactions.append(Transaction(date, description, category, amount))

    # ---------- Category summary (dictionaries) ----------

    def category_totals(self) -> dict:
        totals = {}

        # Adds up the amount for the categories
        for t in self.transactions:
            totals[t.category] = totals.get(t.category, 0.0) + t.amount
        return totals

    def set_budget_limit(self, category: str, limit: float) -> None:
        if limit < 0:
            print("limit must be a postive number")
        else:
            self.budget_limits[category] = limit

    def print_category_summary(self) -> None:
        """Print each category's total and flag categories over budget."""
        totals = self.category_totals()

        # get categories that have transactions or a budget
        categories = set(totals) | set(self.budget_limits)

        for category in categories:
            total = totals.get(category, 0.0)
            spent = -total  # expenses are negative, so flip it to show spending
            line = f"{category} {total:.2f}"
            limit = self.budget_limits.get(category)

            # Checks if  category went over its budget
            if limit is not None and spent > limit: #not None makes sure there is a vlue there, could also be done a diffrent way 
                line += f"  OVER BUDGET by {spent - limit:.2f}"
            print(line)

    # ---------- Monthly matrix (2D lists) ----------

    def build_monthly_matrix(self) -> tuple:
        """
        Build a 2D list: rows = sorted unique categories, columns = months 1-12.
        Returns (categories_list, matrix) where matrix[i][j] is the total
        for categories_list[i] in month j+1.
        """

        # gets each category, but only add it once
        categories = []
        for t in self.transactions:
            if t.category not in categories:
                categories.append(t.category)

        
        matrix = []
        for category in categories:
            row = [0.0] * 12  # this is what  makes the list of the zeroes
            matrix.append(row)

        # go through all the transactions and put them in the right spot
        for t in self.transactions:
            row_index = 0
            for i in range(len(categories)):
                if categories[i] == t.category:
                    row_index = i
                    break

            month_str = t.date[0:2]  
            month_index = int(month_str) - 1  # minus 1 because lists start at 0

            matrix[row_index][month_index] += -(t.amount)  # expenses are negative

        return categories, matrix

    def print_monthly_matrix(self) -> None:
        """Print the monthly matrix as an aligned table with month headers."""
        categories, matrix = self.build_monthly_matrix()

        print("\n___Monthly Spending Matrix___")

        # this prints  all the month names at the top
        print("            ", end="")
        for month in MONTHS:
            print(month + "    ", end="") # the blanks are used for spacing, its not perfect tho 
        print()

        # prints the total for each category for every month
        for i in range(len(categories)):
            print(categories[i] + ": ", end="")
            for value in matrix[i]:
                print(f"{value:.2f}    ", end="")
            print()

    # ---------- Two-pointer refund matching ----------
    # NOTE: Prof suggested i make it so it matches based off type
    # I treied doing it but i could not get it to work before the deadline :(
    # ADD TO READ ME: Category matching  was attemted to be added to the Two-pointer refund matching, but it could not be implimented corectly before the deadline, the only way i got close (still couldnt get it completly working) was to use nested loops (which the directions say not to use) 
    # 
    def find_refund_matches(self) -> list:
        """
        Sort a COPY of self.transactions by amount, then use the two-pointer
        technique (one pointer at each end of the sorted list) to find pairs
        whose amounts sum to approximately 0 (a purchase and its refund).

        Do NOT use a nested loop / brute-force all-pairs search here.
        Return a list of (Transaction, Transaction) tuples.
        """

        # copies the transactions first so i dont mess up the original list
        sorted_tx = []
        for t in self.transactions:
            sorted_tx.append(t)

        # my bubble sort sorts the transactions by amount
        for i in range(len(sorted_tx)):
            for j in range(0, len(sorted_tx) - i - 1):
                if sorted_tx[j].amount > sorted_tx[j + 1].amount:
                    temp = sorted_tx[j]
                    sorted_tx[j] = sorted_tx[j + 1]
                    sorted_tx[j + 1] = temp

        matches = []
        left = 0
        right = len(sorted_tx) - 1

        # starts  with the smallest and biggest  and works inward
        while left < right:
            total = sorted_tx[left].amount + sorted_tx[right].amount

            # im using 0.01 to handle float weirdness
            if abs(total) < 0.01:
                matches.append((sorted_tx[left], sorted_tx[right]))
                left = left + 1
                right = right - 1
            elif total < 0:
                left = left + 1  # if need a bigger amount
            else:
                right = right - 1  # if need a smaller amount

        return matches

    # ---------- Recursive binary search by date ----------

    def find_transactions_by_date(self, target_date: str) -> list:
        # turns the date into YYYYMMDD so it sorts the right way
        def date_key(date_str):
            month, day, year = date_str.split("/")
            return year + month.zfill(2) + day.zfill(2)  # pads month and day with zero so they  at least two char 

         # copies the transactions first so i dont mess up the original list
        sorted_tx = []
        for t in self.transactions:
            sorted_tx.append(t)

        # Modified version of my bubble sort
        for i in range(len(sorted_tx)):
            for j in range(0, len(sorted_tx) - i - 1):
                if date_key(sorted_tx[j].date) > date_key(sorted_tx[j + 1].date):
                    temp = sorted_tx[j]
                    sorted_tx[j] = sorted_tx[j + 1]
                    sorted_tx[j + 1] = temp

        target_key = date_key(target_date)

        # recursive binary search helper thingy
        def rec_search(low, high):
            if low > high:
                return -1  
            mid = (low + high) // 2
            mid_key = date_key(sorted_tx[mid].date)

            if mid_key == target_key:
                return mid
            elif mid_key < target_key:
                return rec_search(mid + 1, high)
            else:
                return rec_search(low, mid - 1)

        found_index = rec_search(0, len(sorted_tx) - 1)

        matches = []
        if found_index != -1:
            matches.append(sorted_tx[found_index])

            # checks if there are more transactions with this date before it
            left = found_index - 1
            while left >= 0 and date_key(sorted_tx[left].date) == target_key:
                matches.insert(0, sorted_tx[left])
                left -= 1

            # checks the transactions after it too
            right = found_index + 1
            while right < len(sorted_tx) and date_key(sorted_tx[right].date) == target_key:
                matches.append(sorted_tx[right])
                right += 1

        return matches

    # ---------- Export / save / load ----------

    def export_report(self, filename: str) -> None:
       
        with open(filename, "w") as f:
            f.write("--- Fintrack Report ---\n\n") #this is the header

            f.write("Category Summary:\n") #prints the category summeries
            for category, total in self.category_totals().items():
                f.write(f"{category}: {total}\n")
            # prints the monthy matrix
            f.write("\nMonthly Matrix:\n")
            categories, grid = self.build_monthly_matrix()

            # writes each category and its monthly numbers
            for i in range(len(categories)):
                f.write(categories[i] + ":")
                for v in grid[i]:
                    f.write(" " + str(v))
                f.write("\n")

        print(f"Report exported to {filename}")

    def save_session(self, filename: str) -> None:
        # saves the budgets and transactions so i can load them next time
        with open(filename, "w") as f:
            f.write("#BUDGETS\n")

            for category, limit in self.budget_limits.items():
                f.write(category + "," + str(limit) + "\n")

            f.write("#TRANSACTIONS\n")

            for t in self.transactions:
                f.write(t.to_line() + "\n")

        print(f"Session saved to {filename}")

    def load_session(self, filename):
        # clear the old stuff before loading the saved session
        with open(filename, "r") as f:
            self.transactions = []
            self.budget_limits = {}
            current_section = ""

            for line in f:
                line = line.strip()

                # these create headers for each data sectiona ansd then add the values 
                if line == "#BUDGETS":
                    current_section = "budgets"
                elif line == "#TRANSACTIONS":
                    current_section = "transactions"
                elif current_section == "budgets":
                    parts = line.split(",")
                    self.budget_limits[parts[0]] = float(parts[1])
                elif current_section == "transactions":
                    parts = line.split(",")
                    self.add_transaction(parts[0], parts[1], parts[2], float(parts[3]))

        print(f"Session loaded from {filename}")


def get_valid_amount(prompt: str) -> float:
    """Repeatedly prompt until the user enters a valid float."""
    # Keepes asking until they enter a number
    while True:
        raw = input(prompt)
        try:  
            return float(raw)
        except ValueError:
            print("That's not a valid number. Please try again.")


def main() -> None:
    tracker = BudgetTracker()

    # Keeps showing the menu until the user chooses to quit
    while True:
        input("Press enter to continue")  # added this so you could see what prints easier

        print("\n===== FinTrack Menu =====")
        print("1. Load transactions from file")
        print("2. View all transactions")
        print("3. Add a new transaction")
        print("4. Category summary")
        print("5. Monthly spending matrix")
        print("6. Set a budget limit")
        print("7. Find refund/purchase matches")
        print("8. Search for a transaction by date")
        print("9. Export report to file")
        print("10. Save session")
        print("11. Load session")
        print("12. Quit")

        choice = input("Choose an option: ").strip()

        if choice == '1':
            print("You choose 1")
            filename = "transactions.txt"
            tracker.load_from_file(filename)

        elif choice == '2':
            # Print all the transactions that have been loaded or added
            for t in tracker.transactions:
                print(t)

        elif choice == '3':
            date = input("Enter date (MM/DD/YYYY): ").strip()
            desc = input("Enter description: ").strip()
            cat = input("Enter category: ").strip()

            amount = get_valid_amount("Enter amount: ")
            amount = amount * -1  # making it negative because this is an expense

            tracker.add_transaction(date, desc, cat, amount)
            print("Transaction added successfully.")

        elif choice == '4':
            tracker.print_category_summary()

        elif choice == '6':
            cat = input("Enter category to budget: ").strip()
            lim = get_valid_amount("Enter monthly limit: ")

            tracker.set_budget_limit(cat, lim)
            print(f"Budget for '{cat}' set to ${lim:.2f}")

        elif choice == "5":  
            tracker.print_monthly_matrix()

        elif choice == "8":  # crashes if you dont input a corectly formatted  date, dont do this
            target_date = input("Enter date to search (MM/DD/YYYY): ").strip()
            results = tracker.find_transactions_by_date(target_date)

            if len(results) == 0:
                print("\nNo transactions found on that date.")
            else:
                print(f"\nFound {len(results)} transaction(s) on {target_date}:")
                for t in results:
                    print(t)

        elif choice == "9":
            filename = "transactions_export.txt"  #This is not user inputable a sit was not told to be in the directions 
            tracker.export_report(filename)

        elif choice == "10":
            filename = "transactions_save.txt"  #This is not user inputable a sit was not told to be in the directions 
            tracker.save_session(filename)

        elif choice == "11":  # no clue if this works needs more testing
            filename = "transactions_save.txt"
            tracker.load_session(filename)

        elif choice == "7":  
            matches = tracker.find_refund_matches()

            if len(matches) == 0:
                print("\nNo refund/purchase matches found.") #prints if no matches
            else:
                print(f"\nFound {len(matches)} match(es):")
                for pair in matches:
                    # I am using the transaction's __str__ method to print it
                    print("MATCH FOUND:")
                    print(f"  {pair[0]}")
                    print(f"  {pair[1]}")

        if choice == "12":
            print("Goodbye!") 
            break


if __name__ == "__main__":
    main()

