"""
gui/dashboard.py
------------------
The main dashboard shown right after login. Displays
summary statistics and provides navigation buttons to
every other screen in the application.
"""

import tkinter as tk
from tkinter import ttk


class DashboardFrame(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app

        # ---- Top navigation bar ----
        navbar = tk.Frame(self, bg="#2c3e50", height=50)
        navbar.pack(fill="x", side="top")

        tk.Label(
            navbar,
            text="Library Management System",
            bg="#2c3e50",
            fg="white",
            font=("Segoe UI", 13, "bold"),
            padx=15,
        ).pack(side="left", pady=10)

        tk.Button(
            navbar,
            text="Logout",
            command=self.app.logout,
            bg="#e74c3c",
            fg="white",
            relief="flat",
            padx=10,
        ).pack(side="right", padx=15, pady=10)

        # ---- Statistics cards ----
        stats_frame = tk.Frame(self)
        stats_frame.pack(fill="x", padx=20, pady=20)

        stats = self.compute_stats()
        labels = [
            ("Total Books", stats["total_books"]),
            ("Total Members", stats["total_members"]),
            ("Books Issued", stats["books_issued"]),
            ("Overdue Books", stats["overdue_books"]),
        ]
        for i, (label, value) in enumerate(labels):
            card = tk.Frame(
                stats_frame, bd=1, relief="solid",
                padx=15, pady=10,
            )
            card.grid(
                row=0, column=i, padx=10, sticky="nsew"
            )
            stats_frame.grid_columnconfigure(
                i, weight=1
            )
            tk.Label(
                card, text=str(value),
                font=("Segoe UI", 20, "bold"),
            ).pack()
            tk.Label(
                card, text=label,
                font=("Segoe UI", 10),
            ).pack()

        # ---- Navigation buttons to other screens ----
        nav_frame = tk.Frame(self)
        nav_frame.pack(pady=30)

        buttons = [
            ("Book Management", self.app.show_books),
            (
                "Member Management",
                self.app.show_members,
            ),
            (
                "Issue / Return",
                self.app.show_issue_return,
            ),
            ("Reports", self.app.show_reports),
        ]
        for i, (text, command) in enumerate(buttons):
            ttk.Button(
                nav_frame, text=text, command=command,
                width=22,
            ).grid(
                row=i // 2, column=i % 2,
                padx=10, pady=10,
            )

    def compute_stats(self):
        db = self.app.db
        total_books = db.fetchone(
            "SELECT COUNT(*) AS c FROM BOOKS"
        )["c"]
        total_members = db.fetchone(
            "SELECT COUNT(*) AS c FROM MEMBERS"
        )["c"]
        books_issued = db.fetchone(
            """SELECT COUNT(*) AS c
               FROM ISSUE_RECORDS
               WHERE return_date IS NULL"""
        )["c"]
        overdue_books = len(
            self.app.transaction_manager
                .get_overdue_books()
        )
        return {
            "total_books": total_books,
            "total_members": total_members,
            "books_issued": books_issued,
            "overdue_books": overdue_books,
        }
