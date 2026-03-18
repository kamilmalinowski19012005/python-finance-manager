import csv
from tkinter import filedialog, messagebox
from utility import execute_query

def export_csv():
    file_path = filedialog.asksaveasfilename(
        defaultextension=".csv",
        filetypes=[("CSV files", "*.csv")],
        title="Save Expenses to CSV"
    )
    if not file_path:
        return
        
    try:
        rows = execute_query("""
            SELECT e.date, e.amount, c.name
            FROM expenses e
            LEFT JOIN categories c ON e.category_id = c.id
            ORDER BY e.date ASC
        """)

        with open(file_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f, delimiter=';')
            writer.writerow(["Date", "Amount", "Category"])
            writer.writerows(rows)

        messagebox.showinfo("Success", "CSV exported successfully!")

    except Exception as e:
        messagebox.showerror("Error", f"Failed to export CSV: {e}")
