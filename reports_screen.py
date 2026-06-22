"""
gui/reports_screen.py
-----------------------
Screen for viewing the four standard reports: all
books, issued books, overdue books with fines, and a
single member's transaction history.
"""

import tkinter as tk
from tkinter import ttk


class ReportsFrame(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.report_manager = app.report_manager

        header = tk.Frame(self)
        header.pack(fill="x", padx=15, pady=10)
        tk.Button(
            header,
            text="< Back to Dashboard",
            command=self.app.show_dashboard,
        ).pack(side="left")
        tk.Label(
            header, text="Reports",
            font=("Segoe UI", 14, "bold"),
        ).pack(side="left", padx=20)

        # ---- Report selector tabs ----
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(
            fill="both", expand=True, padx=15, pady=10
        )

        self.all_books_tab = self.build_table_tab(
            "All Books",
            (
                "book_id", "title", "author",
                "category", "available_qty",
                "total_qty",
            ),
            (
                "Book ID", "Title", "Author",
                "Category", "Available", "Total",
            ),
        )
        self.issued_tab = self.build_table_tab(
            "Issued Books",
            (
                "issue_id", "title", "member_name",
                "issue_date", "due_date",
            ),
            (
                "Issue ID", "Title", "Member",
                "Issue Date", "Due Date",
            ),
        )
        self.overdue_tab = self.build_table_tab(
            "Overdue Books",
            (
                "book_id", "title", "member_name",
                "due_date", "days_late", "fine",
            ),
            (
                "Book ID", "Title", "Member",
                "Due Date", "Days Late",
                "Fine (\u20b9)",
            ),
        )
        history = self.build_history_tab()
        self.history_tab = history[0]
        self.history_member_entry = history[1]

        self.load_all_books()
        self.load_issued()
        self.load_overdue()

    def build_table_tab(self, label, columns, headings):
        frame = tk.Frame(self.notebook)
        self.notebook.add(frame, text=label)
        tree = ttk.Treeview(
            frame, columns=columns, show="headings",
            height=15,
        )
        for col, head in zip(columns, headings):
            tree.heading(col, text=head)
            tree.column(col, width=120)
        tree.pack(
            fill="both", expand=True, padx=10, pady=10
        )
        frame.tree = tree
        return frame

    def build_history_tab(self):
        frame = tk.Frame(self.notebook)
        self.notebook.add(
            frame, text="Member History"
        )

        search_row = tk.Frame(frame)
        search_row.pack(fill="x", padx=10, pady=10)
        tk.Label(
            search_row, text="Member ID:"
        ).pack(side="left")
        member_entry = ttk.Entry(
            search_row, width=20
        )
        member_entry.pack(side="left", padx=8)
        ttk.Button(
            search_row, text="Load History",
            command=self.load_history,
        ).pack(side="left")

        columns = (
            "issue_id", "title", "issue_date",
            "due_date", "return_date", "fine",
        )
        headings = (
            "Issue ID", "Title", "Issue Date",
            "Due Date", "Return Date",
            "Fine (\u20b9)",
        )
        tree = ttk.Treeview(
            frame, columns=columns, show="headings",
            height=13,
        )
        for col, head in zip(columns, headings):
            tree.heading(col, text=head)
            tree.column(col, width=120)
        tree.pack(
            fill="both", expand=True, padx=10, pady=10
        )
        frame.tree = tree
        return frame, member_entry

    def load_all_books(self):
        tree = self.all_books_tab.tree
        for row in tree.get_children():
            tree.delete(row)
        rm = self.report_manager
        for book in rm.all_books_report():
            tree.insert("", "end", values=(
                book["book_id"], book["title"],
                book["author"], book["category"],
                book["available_qty"],
                book["total_qty"],
            ))

    def load_issued(self):
        tree = self.issued_tab.tree
        for row in tree.get_children():
            tree.delete(row)
        rm = self.report_manager
        for record in rm.issued_books_report():
            tree.insert("", "end", values=(
                record["issue_id"], record["title"],
                record["member_name"],
                record["issue_date"],
                record["due_date"],
            ))

    def load_overdue(self):
        tree = self.overdue_tab.tree
        for row in tree.get_children():
            tree.delete(row)
        rm = self.report_manager
        for record in rm.overdue_books_report():
            tree.insert("", "end", values=(
                record["book_id"], record["title"],
                record["member_name"],
                record["due_date"],
                record["days_late"], record["fine"],
            ))

    def load_history(self):
        member_id = (
            self.history_member_entry.get().strip()
        )
        tree = self.history_tab.tree
        for row in tree.get_children():
            tree.delete(row)
        if not member_id:
            return
        rm = self.report_manager
        history = rm.member_history_report(
            member_id
        )
        for record in history:
            return_date = (
                record["return_date"]
                or "Not returned"
            )
            tree.insert("", "end", values=(
                record["issue_id"], record["title"],
                record["issue_date"],
                record["due_date"],
                return_date, record["fine"],
            ))
