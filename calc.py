import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import csv

root = tk.Tk()
root.title("Employee Tip Distribution")
root.geometry("800x700")


# ==========================
# SCROLLABLE WINDOW
# ==========================

canvas = tk.Canvas(root)
scrollbar = tk.Scrollbar(root, orient="vertical", command=canvas.yview)

scrollable_frame = tk.Frame(canvas)

scrollable_frame.bind(
    "<Configure>",
    lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
)

canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
canvas.configure(yscrollcommand=scrollbar.set)

canvas.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")


def on_mousewheel(event):
    canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")


canvas.bind_all("<MouseWheel>", on_mousewheel)
canvas.bind_all("<Button-4>", lambda e: canvas.yview_scroll(-1, "units"))
canvas.bind_all("<Button-5>", lambda e: canvas.yview_scroll(1, "units"))

# TOP MESSAGES
message1 = tk.Label(
    scrollable_frame,
    text="Welcome to Employee Tip Distribution",
    font=("Arial", 12, "bold")
)

message1.pack(pady=5)


message2 = tk.Label(
    scrollable_frame,
    text="Enter Total Tip Amount, Employee Name, and Hours worked below for each employee.",
    font=("Arial", 10),
    fg="gray"
)

message2.pack(pady=5)

message3 = tk.Label(
    scrollable_frame,
    text="Click the Enter/ <Return> key to Add more or click the Add Employee button at the top.",
    font=("Arial", 10),
    fg="gray"
)

message3.pack(pady=5)

message4 = tk.Label(
    scrollable_frame,
    text="Once all information is added just click Calculate Payouts.",
    font=("Arial", 10),
    fg="blue"
)

message4.pack(pady=5)

# ==========================
# FUNCTIONS
# ==========================


def add_employee():

    name = name_entry.get().strip()

    if not name:
        messagebox.showerror("Error", "Enter an employee name.")
        name_entry.focus_set()
        return

    try:
        hours = float(hours_entry.get())
    except ValueError:
        messagebox.showerror("Error", "Hours must be a number.")
        hours_entry.focus_set()
        return

    employees.append((name, hours))

    table.insert(
        "",
        tk.END,
        values=(name, hours)
    )

    name_entry.delete(0, tk.END)
    hours_entry.delete(0, tk.END)

    # Return cursor to Employee Name field
    name_entry.focus_set()


def delete_employee():

    selected = table.selection()

    if not selected:
        messagebox.showinfo(
            "Delete Employee",
            "Select one or more employees first."
        )
        return

    confirm = messagebox.askyesno(
        "Confirm Delete",
        f"Delete {len(selected)} selected employee(s)?"
    )

    if not confirm:
        return

    employees_to_remove = []

    # Get selected employees
    for item in selected:
        values = table.item(item, "values")

        name = values[0]
        hours = float(values[1])

        employees_to_remove.append((name, hours))

        # Remove from table
        table.delete(item)

    # Remove from employee list
    for employee in employees_to_remove:
        if employee in employees:
            employees.remove(employee)

    # Clear payout results after changes
    for item in payout_table.get_children():
        payout_table.delete(item)

    calculation_display.delete(
        "1.0",
        tk.END
    )

    # Update employee count if you have a status label
    try:
        status_message.config(
            text=f"Employees: {len(employees)}"
        )
    except:
        pass


def import_csv():

    filename = filedialog.askopenfilename(
        title="Select Employee CSV",
        filetypes=[("CSV Files", "*.csv")]
    )

    if not filename:
        return

    try:

        with open(filename, newline="", encoding="utf-8-sig") as file:

            reader = csv.reader(file)

            # Skip header row if present
            header = next(reader)

            if header[0].lower() not in ["employee", "name"]:
                file.seek(0)
                reader = csv.reader(file)

            for row in reader:

                if len(row) < 2:
                    continue

                name = row[0].strip()

                try:
                    hours = float(row[1])
                except ValueError:
                    continue

                employees.append((name, hours))

                table.insert(
                    "",
                    tk.END,
                    values=(name, hours)
                )

        messagebox.showinfo(
            "Success",
            "Employees imported successfully."
        )

    except Exception as e:
        messagebox.showerror(
            "Import Error",
            str(e)
        )


def calculate_payouts():

    try:
        total_sales = float(total_entry.get().replace(",", ""))
    except ValueError:
        messagebox.showerror("Error", "Enter a valid sales amount.")
        return

    if len(employees) == 0:
        messagebox.showerror("Error", "Add at least one employee.")
        return

    total_hours = sum(hours for _, hours in employees)

    if total_hours == 0:
        messagebox.showerror("Error", "Total hours cannot be zero.")
        return

    try:
        tip_percentage = float(percentage_entry.get()) / 100
    except ValueError:
        messagebox.showerror(
            "Error",
            "Enter a valid tip percentage.")
        return

    pool = total_sales * tip_percentage

    for item in payout_table.get_children():
        payout_table.delete(item)

    calculation_display.delete("1.0", tk.END)

    calculation_display.insert(
        tk.END,
        f"Total Sales: ${total_sales:.2f}\n"
    )

    calculation_display.insert(
        tk.END,
        f"{tip_percentage * 100:.1f}% Tip Pool: "
        f"${total_sales:.2f} × {tip_percentage * 100:.1f}% "
        f"= ${pool:.2f}\n"
    )

    calculation_display.insert(
        tk.END,
        f"Total Hours Worked: {total_hours:.2f}\n\n"
    )

    for name, hours in employees:

        payout = hours / total_hours * pool

        payout_table.insert(
            "",
            tk.END,
            values=(name, f"${payout:.2f}")
        )

        calculation_display.insert(
            tk.END,
            f"{name}\n"
        )

        calculation_display.insert(
            tk.END,
            f"({hours:.2f} ÷ {total_hours:.2f}) × ${pool:.2f} = ${payout:.2f}\n\n"
        )


def delete_all_employees():

    if not employees:
        messagebox.showinfo(
            "Delete All Employees",
            "There are no employees to delete."
        )
        return

    confirm = messagebox.askyesno(
        "Confirm Delete All",
        f"Delete all {len(employees)} employee(s)?"
    )

    if not confirm:
        return

    # Clear employee list
    employees.clear()

    # Clear employee table
    for item in table.get_children():
        table.delete(item)

    # Clear payout table
    for item in payout_table.get_children():
        payout_table.delete(item)

    # Clear calculation display
    calculation_display.delete(
        "1.0",
        tk.END
    )

    # Update status label (if it exists)
    try:
        status_message.config(
            text="Employees: 0"
        )
    except:
        pass

    messagebox.showinfo(
        "Success",
        "All employees have been deleted."
    )

# ==========================
# BUTTONS
# ==========================


button_frame = tk.Frame(scrollable_frame)
button_frame.pack(pady=15)

tk.Button(
    button_frame,
    text="Add Employee",
    width=18,
    command=add_employee
).grid(row=0, column=0, padx=5)

tk.Button(
    button_frame,
    text="Import CSV",
    width=18,
    command=import_csv
).grid(row=0, column=1, padx=5)

tk.Button(
    button_frame,
    text="Delete Selected",
    width=18,
    command=delete_employee
).grid(row=0, column=2, padx=5)

tk.Button(
    button_frame,
    text="Calculate Payouts",
    width=18,
    command=calculate_payouts
).grid(row=0, column=3, padx=5)

delete_all_button = tk.Button(
    button_frame,
    text="Delete All Employees",
    command=delete_all_employees,
    bg="red",
    fg="white"
)

delete_all_button.grid(
    row=0,
    column=4,
    padx=5,
    pady=5
)
# ==========================
# DATA
# ==========================

employees = []

# ==========================
# INPUT SECTION
# ==========================

tk.Label(scrollable_frame, text="Total Tip Amount",
         font=("Arial", 12, "bold")).pack(pady=(10, 0))

total_entry = tk.Entry(scrollable_frame, width=25)
total_entry.pack()

tk.Label(scrollable_frame, text="Employee Name").pack(pady=(10, 0))

name_entry = tk.Entry(scrollable_frame, width=25)
name_entry.pack()

tk.Label(scrollable_frame, text="Hours Worked").pack(pady=(10, 0))

hours_entry = tk.Entry(scrollable_frame, width=25)
hours_entry.pack()

# <Return> move to next field
hours_entry.bind("<Return>", lambda event: add_employee())

total_entry.bind("<Return>", lambda e: name_entry.focus_set())
name_entry.bind("<Return>", lambda e: hours_entry.focus_set())
hours_entry.bind("<Return>", lambda e: add_employee())

# ==========================
# TIP PERCENTAGE INPUT
# ==========================

tk.Label(
    scrollable_frame,
    text="Tip Percentage (%)"
).pack(pady=(10, 0))

percentage_entry = tk.Entry(
    scrollable_frame,
    width=25
)

percentage_entry.insert(
    0,
    "15"
)

percentage_entry.pack()

# ==========================
# UP/DOWN ARROW NAVIGATION
# ==========================


def move_up(event):
    current = root.focus_get()

    if current == name_entry:
        total_entry.focus_set()

    elif current == hours_entry:
        name_entry.focus_set()

    return "break"


def move_down(event):
    current = root.focus_get()

    if current == total_entry:
        name_entry.focus_set()

    elif current == name_entry:
        hours_entry.focus_set()

    return "break"


total_entry.bind("<Down>", move_down)
name_entry.bind("<Down>", move_down)
hours_entry.bind("<Down>", move_down)

total_entry.bind("<Up>", move_up)
name_entry.bind("<Up>", move_up)
hours_entry.bind("<Up>", move_up)


# ==========================
# EMPLOYEE HOURS TABLE
# ==========================

tk.Label(
    scrollable_frame,
    text="Employee Hours",
    font=("Arial", 12, "bold")
).pack(pady=(20, 0))


columns = ("Employee", "Hours")

# Frame to hold table + scrollbar
employee_table_frame = tk.Frame(scrollable_frame)
employee_table_frame.pack(
    fill="x",
    padx=20,
    pady=5
)


table_scrollbar = tk.Scrollbar(
    employee_table_frame,
    orient="vertical"
)

table_scrollbar.pack(
    side="right",
    fill="y"
)


table = ttk.Treeview(
    employee_table_frame,
    columns=columns,
    show="headings",
    height=8,
    selectmode="extended",
    yscrollcommand=table_scrollbar.set
)


table_scrollbar.config(
    command=table.yview
)


table.heading(
    "Employee",
    text="Employee"
)

table.heading(
    "Hours",
    text="Hours Worked"
)


table.column(
    "Employee",
    width=250
)

table.column(
    "Hours",
    width=150
)


table.pack(
    side="left",
    fill="both",
    expand=True
)

# ==========================
# EMPLOYEE PAYOUTS TABLE
# ==========================

tk.Label(
    scrollable_frame,
    text="Employee Payouts",
    font=("Arial", 12, "bold")
).pack(pady=(20, 0))


payout_columns = ("Employee", "Payout")


# Frame to hold payout table + scrollbar
payout_table_frame = tk.Frame(scrollable_frame)

payout_table_frame.pack(
    fill="x",
    padx=20,
    pady=5
)


payout_scrollbar = tk.Scrollbar(
    payout_table_frame,
    orient="vertical"
)

payout_scrollbar.pack(
    side="right",
    fill="y"
)


payout_table = ttk.Treeview(
    payout_table_frame,
    columns=payout_columns,
    show="headings",
    height=8,
    yscrollcommand=payout_scrollbar.set
)


payout_scrollbar.config(
    command=payout_table.yview
)


payout_table.heading(
    "Employee",
    text="Employee"
)

payout_table.heading(
    "Payout",
    text="Total Payout"
)


payout_table.column(
    "Employee",
    width=250
)

payout_table.column(
    "Payout",
    width=150
)


payout_table.pack(
    side="left",
    fill="both",
    expand=True
)
# ==========================
# CALCULATIONS
# ==========================

tk.Label(
    scrollable_frame,
    text="Calculation Details",
    font=("Arial", 12, "bold")
).pack(pady=(20, 0))


# Frame for calculation box + scrollbar
calculation_frame = tk.Frame(scrollable_frame)

calculation_frame.pack(
    fill="both",
    padx=20,
    pady=5
)


calculation_scrollbar = tk.Scrollbar(
    calculation_frame,
    orient="vertical"
)

calculation_scrollbar.pack(
    side="right",
    fill="y"
)


calculation_display = tk.Text(
    calculation_frame,
    height=12,
    width=90,
    wrap="word",
    yscrollcommand=calculation_scrollbar.set
)


calculation_scrollbar.config(
    command=calculation_display.yview
)


calculation_display.pack(
    side="left",
    fill="both",
    expand=True
)


# ==========================
# INSTRUCTIONS
# ==========================

tk.Label(
    scrollable_frame,
    text="How to Use Employee Tip Distribution",
    font=("Arial", 12, "bold")
).pack(pady=(20, 5))


# Frame for instructions + scrollbar
instructions_frame = tk.Frame(scrollable_frame)

instructions_frame.pack(
    fill="both",
    padx=20,
    pady=5
)


instructions_scrollbar = tk.Scrollbar(
    instructions_frame,
    orient="vertical"
)

instructions_scrollbar.pack(
    side="right",
    fill="y"
)


instructions = tk.Text(
    instructions_frame,
    height=10,
    width=80,
    wrap="word",
    bg="#f2f2f2",
    yscrollcommand=instructions_scrollbar.set
)


instructions_scrollbar.config(
    command=instructions.yview
)


instructions.pack(
    side="left",
    fill="both",
    expand=True
)


instructions_text = """
Instructions:

1. Enter the Total Tip Sales amount.
   - Commas and decimals are accepted.
   - Example: 1,500.00

2. Enter the Tip Percentage.
   - Default is 15%.
   - Change this value if needed.
   - Example: 18 for an 18% tip pool.

3. Add employees:
   - Enter the employee name.
   - Enter hours worked.
   - Press Enter or click Add Employee.

4. Managing employees:
   - Select one or more employees from the Employee Hours table.
   - Use Delete Selected to remove employees.
   - Verify names and hours before calculating.

5. Calculate payouts:
   - Click Calculate Payouts.
   - Review the Employee Payouts table.
   - Review the calculation breakdown.

6. Importing employees:
   - Use the CSV import option to load employee names and hours.
   - CSV format:

       Employee, Hours
       John, 40
       Sarah, 35

7. Before distributing tips:
   - Verify total hours.
   - Confirm payout amounts.
   - Make corrections before finalizing.

8. Delete multiple Employees:
    - Click on Employee and at the top click Delete Selected
    - For multiple Employees hold Ctrl key and click 2 or more Employees
    - Once verified selected employees should automatically be highlighted
    - At the top of the page select Delete Selected

9. Delete all at once
    - Click Delete All Employees option to clear all Employees
"""


instructions.insert(
    tk.END,
    instructions_text
)


# Make instructions read-only
instructions.config(
    state="disabled"
)

# Information text below calculation window
info_text = tk.Label(
    scrollable_frame,
    text="Tip payouts are calculated based on hours worked.",
    font=("Arial", 10),
    fg="gray"
)

info_text.pack(
    pady=10
)

info_text = tk.Label(
    scrollable_frame,
    text="Creator: JRC: 2026",
    font=("Arial", 10),
    fg="gray"
)

info_text.pack(
    pady=10
)

root.mainloop()
