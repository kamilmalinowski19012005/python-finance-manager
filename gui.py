from utility import (
    add_expense,
    delete_expense,
    show_categories,
    add_category,
    delete_category,
    get_expenses,
    update_expense,
    execute_query
)
from export_csv import export_csv
from graphs import show_chart
from tkinter import *
from tkinter import ttk, messagebox
import tkinter.font as font
import os
from datetime import datetime

def format_display_date(date_str: str) -> str:
    try:
        return datetime.strptime(date_str, "%Y-%m-%d").strftime("%d.%m.%Y")
    except:
        return date_str
    
def add_placeholder(entry: Entry, placeholder: str):
    entry.insert(0, placeholder)
    entry.config(fg="gray")

    def on_focus_in(event):
        if entry.get() == placeholder:
            entry.delete(0, "end")
            entry.config(fg="black")

    def on_focus_out(event):
        if entry.get() == "":
            entry.insert(0, placeholder)
            entry.config(fg="gray")

    entry.bind("<FocusIn>", on_focus_in)
    entry.bind("<FocusOut>", on_focus_out)

def make_boxes(labels: list, text: str, x: int, y: int, placeholder_index: int = None, placeholder_text: str = "",  
              dropdown_index: int = None, dropdown_values: list = None, submit_callback=None) -> list:
    box = LabelFrame(root, text=text, padx=10, pady=10, bg="#ffffff", relief="flat", highlightthickness=2, highlightbackground="#333333")
    box.place(x=x, y=y)

    entries = []

    for i, lbl in enumerate(labels):
        Label(box, text=lbl, fg="#333333", bg="#ffffff").grid(row=i, column=0, sticky='w', pady=3)
        if dropdown_index is not None and i == dropdown_index:
            entry = ttk.Combobox(box, values=dropdown_values, width=17)
            entry.set("Select an option")
        else:
            entry = Entry(box, width=20)
            if placeholder_index is not None and i == placeholder_index:
                add_placeholder(entry, placeholder_text)
        entry.grid(row=i, column=1, pady=3)
        entries.append(entry)

    if submit_callback:
        submit_btn = Button(
            box,
            text="Submit",
            bg="#4a90e2",
            fg="white",
            activebackground="#357ABD",
            activeforeground="white",
            font=("Roboto", 12, "bold"),
            relief="flat",
            padx=10,
            pady=5,
            cursor="hand2",
            command=lambda: submit_callback(entries)
        )
        submit_btn.grid(row=len(labels), column=0, columnspan=2, pady=10)

        return entries

def confirm_delete_expense(item_id):
    values = expense_tree.item(item_id, "values")
    date = values[0]
    amount = float(values[1])
    category_name = values[2]

    category_id = execute_query("SELECT id FROM categories WHERE name = ?", (category_name,))[0][0]

    if messagebox.askyesno("Confirm Delete", f"Delete expense of {amount} on {date}?"):
        delete_expense(expense_id=item_id, date_str=date, amount=amount, category_id=category_id)
        refresh_expenses()
        refresh_summary()

def confirm_delete_category(item_id):
    category_name = category_tree.item(item_id, "values")

    if messagebox.askyesno("Confirm Delete", f"Delete category '{category_name}'?"):
        delete_category(item_id)
        refresh_categories()
        refresh_expenses()
        refresh_summary()

def tree_on_right_click(event, tree, is_expense = True):
    item_id = tree.identify_row(event.y)
    if not item_id:
        return
    
    tree.selection_set(item_id)

    menu = Menu(root, tearoff = 0)
    if is_expense:
        menu.add_command(label="Delete Expense", command=lambda: confirm_delete_expense(item_id))
    else:
        menu.add_command(label="Delete Category", command=lambda: confirm_delete_category(item_id))
    
    menu.post(event.x_root, event.y_root)

def display_data(labels: list, output: list, text: str, x: int, y: int):
    box = LabelFrame(root, text=text, padx=10, pady=10, bg="#ffffff", relief="flat", highlightthickness=2, highlightbackground="#333333")
    box.place(x=x, y=y)

    tree = ttk.Treeview(box, columns=labels, show='headings')
    for col in labels:
        tree.heading(col, text=col)
        tree.column(col, width=120, anchor='center')

    for row in output:
        tree.insert("", "end", values=row)

    tree.pack(side='left', fill='both', expand=True)

    scrollbar = ttk.Scrollbar(box, orient="vertical", command=tree.yview)
    tree.configure(yscroll=scrollbar.set)
    scrollbar.pack(side='right', fill='y')

    return tree

def submit_expense(entries):
    date_str = entries[0].get()
    amount_str = entries[1].get()
    category_name = entries[2].get()

    if not date_str or not amount_str or category_name == "Select an option":
        messagebox.showerror("Error", "Please fill all fields correctly")
        return

    try:
        amount = float(amount_str)
    except ValueError:
        messagebox.showerror("Error", "Amount must be a number")
        return

    result = execute_query("SELECT id FROM categories WHERE name = ?", (category_name,))
    if not result:
        messagebox.showerror("Error", "Category not found")
        return
    category_id = result[0][0]

    try:
        add_expense(date_str, amount, category_id)
        messagebox.showinfo("Success", "Expense added successfully")
        refresh_expenses()
        refresh_summary()
    except Exception as e:
        messagebox.showerror("Error", str(e))


def submit_category(entries):
    name = entries[0].get().strip()
    if not name:
        messagebox.showerror("Error", "Category name cannot be empty")
        return
    try:
        add_category(name)
        messagebox.showinfo("Success", "Category added successfully")
        refresh_categories()
        categories = [c[1] for c in Show_Categories()]
        expense_tree_entries[2]['values'] = categories
    except Exception as e:
        messagebox.showerror("Error", str(e))

def refresh_expenses():
    for item in expense_tree.get_children():
        expense_tree.delete(item)
    
    output = execute_query("""
        SELECT e.id, e.date, e.amount, c.name
        FROM expenses e
        JOIN categories c ON e.category_id = c.id
        ORDER BY e.date ASC, e.amount ASC
    """)
    
    for row in output:
        row_display = (format_display_date(row[1]), row[2], row[3])
        expense_tree.insert("", "end", iid=row[0], values=row_display)


def refresh_categories():
    for item in category_tree.get_children():
        category_tree.delete(item)
    output = execute_query("SELECT id, name FROM categories")
    for row in output:
        category_tree.insert("", "end", iid=row[0], values=[row[1]])

def refresh_summary():
    try:
        count = execute_query("SELECT COUNT(*) FROM expenses")[0][0]

        for widget in summary_box.winfo_children():
            widget.destroy()

        if count == 0:
            Label(summary_box, text="First expense: N/A", bg="#ffffff", fg="#4a90e2").pack(anchor="w")
            Label(summary_box, text="Last expense: N/A", bg="#ffffff", fg="#4a90e2").pack(anchor="w")
            Label(summary_box, text="Total expenses: 0", bg="#ffffff", fg="#4a90e2").pack(anchor="w")
            return

        first_date, last_date = execute_query("SELECT MIN(date), MAX(date) FROM expenses")[0]

        first_date_display = format_display_date(first_date)
        last_date_display = format_display_date(last_date)
        grand_total = get_expenses(first_date, last_date, category_id=None)

        Label(summary_box, text=f"First expense: {first_date_display}", bg="#ffffff", fg="#4a90e2").pack(anchor="w")
        Label(summary_box, text=f"Last expense: {last_date_display}", bg="#ffffff", fg="#4a90e2").pack(anchor="w")
        Label(summary_box, text=f"Total expenses: {grand_total}", bg="#ffffff", fg="#4a90e2", font=("Roboto", 12, "bold")).pack(anchor="w")

    except Exception as e:
        messagebox.showerror("Error", f"Database error while updating summary: {e}")
    


root = Tk()
root.unbind("<F11>")
root.unbind("<Escape>") 
root.resizable(False, False)
root.title("Data Expenses Software")
root.geometry("1000x700")
root.config(bg="#ffffff")

font_path = os.path.join(os.getcwd(), "Roboto-Regular.ttf")

root.tk.call('font', 'create', 'RobotoCustom', '-family', 'Roboto', '-size', 14)

default_font = font.nametofont("TkDefaultFont")
default_font.configure(family="Roboto", size=14)

header_font = font.Font(root=root, family="Roboto", size=24, weight="bold")

labels_expense = ["Date", "Amount", "Category"]
labels_category = ["Name"]

categories = [c[1] for c in show_categories()]

title_label = Label(
    root,
    text="Personal Finance Tracker",
    font=header_font,
    bg="#ffffff",
    fg="#333333"
)
title_label.place(x=500, y=10, anchor="n") 

expense_entries = make_boxes(
    labels_expense,
    "Data Input (Expenses)",
    x=50,
    y=80,
    placeholder_index=0,
    placeholder_text="DD.MM.YYYY",
    dropdown_index=2,
    dropdown_values=categories,
    submit_callback=submit_expense
)

category_entries = make_boxes(
    labels_category,
    "Data Input (Categories)",
    x=310,
    y=80,
    submit_callback=submit_category
)
title_label2 = Label(
    root,
    text="Right-click a category or an expense \nin the table below to delete it.",
    font=("Roboto", 8, "bold"),
    bg="#ffffff",
    fg="#333333",
    justify="left"
)
title_label2.place(x=410, y=264, anchor="n") 

expense_tree = display_data(
    ["Date", "Amount", "Category"],
    execute_query("""
        SELECT e.date, e.amount, c.name
        FROM expenses e
        JOIN categories c ON e.category_id = c.id
        ORDER BY e.date ASC , e.amount ASC
    """),
    "Expenses",
    x=50,
    y=320
)

category_tree = display_data(
    ["Name"],
    execute_query("SELECT name FROM categories"),
    "Categories",
    x=480,
    y=320
)

summary_box = LabelFrame(root, text="Summary", padx=10, pady=10,
                         bg="#ffffff", relief="flat", highlightthickness=2,
                         highlightbackground="#4a90e2")
summary_box.place(x=680, y=80, width=275, height=150)
refresh_summary()

export_box = LabelFrame(
    root,
    text="Export & Visualization",
    padx=10,
    pady=10,
    bg="#ffffff",
    relief="flat",
    highlightthickness=2,
    highlightbackground="#4a90e2"
)
export_box.place(x=680, y=250, width=275, height=155)#000000#FFFFFF#FFFFFF#000000#FFFFFF#FFFFFF#FFFFFF#FFFFFF#FFFFFF

export_btn = Button(
    export_box,
    text="Export CSV",
    bg="#4a90e2",
    fg="white",
    activebackground="#357ABD",
    activeforeground="white",
    font=("Roboto", 12, "bold"),
    relief="flat",
    padx=10,
    pady=5,
    cursor="hand2",
    command=export_csv
)
export_btn.pack(pady=5, fill="x")

export_btn2 = Button(
    export_box,
    text="Show graphs",
    bg="#4a90e2",
    fg="white",
    activebackground="#357ABD",
    activeforeground="white",
    font=("Roboto", 12, "bold"),
    relief="flat",
    padx=15,
    pady=5,
    cursor="hand2",
    command=lambda: show_chart(root)
)
export_btn2.pack(pady=5, fill="x")

expense_tree_entries = expense_entries
expense_tree.bind("<Button-3>", lambda e: tree_on_right_click(e, expense_tree, is_expense=True))
category_tree.bind("<Button-3>", lambda e: tree_on_right_click(e, category_tree, is_expense=False))

root.mainloop()
