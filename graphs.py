from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from tkinter import Toplevel, messagebox
from utility import execute_query
from datetime import datetime

def show_chart(root):
    data = execute_query("""
        SELECT c.name, SUM(e.amount)
        FROM expenses e
        LEFT JOIN categories c ON e.category_id = c.id
        GROUP BY c.id
    """)

    if not data:
        messagebox.showinfo("Info", "No expenses to display.")
        return

    labels = [row[0] for row in data]
    totals = [row[1] for row in data]

    time_data = execute_query("""
        SELECT date, SUM(amount)
        FROM expenses
        GROUP BY date
        ORDER BY date
    """)
    dates = [datetime.strptime(row[0], "%Y-%m-%d") for row in time_data]
    totals_by_date = [row[1] for row in time_data]

    win = Toplevel(root)
    win.title("Expense Charts")

    fig = Figure(figsize=(8, 5), dpi=100)

    ax1 = fig.add_subplot(121)
    ax1.pie(totals, labels=labels, autopct="%1.1f%%")
    ax1.set_title("Expenses by Category")

    ax2 = fig.add_subplot(122)
    ax2.plot(dates, totals_by_date, marker='o')
    ax2.set_title("Expenses Over Time")
    ax2.set_xlabel("Date")
    ax2.set_ylabel("Total Expense")
    fig.autofmt_xdate(rotation=45)

    canvas = FigureCanvasTkAgg(fig, master=win)
    canvas.draw()
    canvas.get_tk_widget().pack()