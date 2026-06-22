"""
main.py
--------
Entry point for the Library Management System desktop
application. Builds the Tkinter window, wires up the
database and business-logic managers, and shows the
login screen first.
"""

import tkinter as tk
from tkinter import ttk, messagebox

from database.db_manager import Database, get_db_path
from logic.auth import verify_login
from logic.book_manager import BookManager
from logic.member_manager import MemberManager
from logic.transaction_manager import (
    TransactionManager,
)
from logic.report_manager import ReportManager

from gui.dashboard import DashboardFrame
from gui.book_screen import BookScreenFrame
from gui.member_screen import MemberScreenFrame
from gui.issue_return_screen import IssueReturnFrame
from gui.reports_screen import ReportsFrame


class LibraryApp(tk.Tk):
    """
    Root application window. Holds shared state and
    swaps screens (frames).
    """

    def __init__(self):
        super().__init__()
        self.title("Library Management System")
        self.geometry("900x600")
        self.minsize(800, 550)

        # ---- Database and business-logic managers ----
        # (shared across all screens)
        self.db = Database(get_db_path())
        self.book_manager = BookManager(self.db)
        self.member_manager = MemberManager(self.db)
        self.transaction_manager = TransactionManager(
            self.db, self.book_manager,
            self.member_manager,
        )
        self.report_manager = ReportManager(
            self.db, self.transaction_manager
        )

        self.current_user = None

        # ---- Container for the visible screen ----
        self.container = tk.Frame(self)
        self.container.pack(fill="both", expand=True)

        self.frames = {}
        self.show_login()

    # ------------------------------------------------
    # Screen management
    # ------------------------------------------------
    def clear_container(self):
        for widget in self.container.winfo_children():
            widget.destroy()

    def show_login(self):
        self.clear_container()
        LoginFrame(self.container, self).pack(
            fill="both", expand=True
        )

    def show_dashboard(self):
        self.clear_container()
        DashboardFrame(self.container, self).pack(
            fill="both", expand=True
        )

    def show_books(self):
        self.clear_container()
        BookScreenFrame(self.container, self).pack(
            fill="both", expand=True
        )

    def show_members(self):
        self.clear_container()
        MemberScreenFrame(self.container, self).pack(
            fill="both", expand=True
        )

    def show_issue_return(self):
        self.clear_container()
        IssueReturnFrame(self.container, self).pack(
            fill="both", expand=True
        )

    def show_reports(self):
        self.clear_container()
        ReportsFrame(self.container, self).pack(
            fill="both", expand=True
        )

    def logout(self):
        self.current_user = None
        self.show_login()

    def on_close(self):
        self.db.close()
        self.destroy()


class LoginFrame(tk.Frame):
    """Login screen shown when the application starts."""

    def __init__(self, parent, app: LibraryApp):
        super().__init__(parent)
        self.app = app

        wrapper = tk.Frame(self)
        wrapper.place(
            relx=0.5, rely=0.4, anchor="center"
        )

        tk.Label(
            wrapper,
            text="Library Management System",
            font=("Segoe UI", 18, "bold"),
        ).grid(
            row=0, column=0, columnspan=2,
            pady=(0, 20),
        )

        tk.Label(
            wrapper, text="Username:",
            font=("Segoe UI", 11),
        ).grid(
            row=1, column=0, sticky="e",
            padx=5, pady=8,
        )
        self.username_entry = ttk.Entry(
            wrapper, width=28
        )
        self.username_entry.grid(
            row=1, column=1, pady=8
        )

        tk.Label(
            wrapper, text="Password:",
            font=("Segoe UI", 11),
        ).grid(
            row=2, column=0, sticky="e",
            padx=5, pady=8,
        )
        self.password_entry = ttk.Entry(
            wrapper, width=28, show="*"
        )
        self.password_entry.grid(
            row=2, column=1, pady=8
        )

        ttk.Button(
            wrapper, text="Login",
            command=self.attempt_login,
        ).grid(
            row=3, column=0, columnspan=2, pady=20
        )

        tk.Label(
            wrapper,
            text="Default credentials: "
                 "admin / admin123",
            font=("Segoe UI", 8),
            fg="gray",
        ).grid(row=4, column=0, columnspan=2)

        self.bind_all(
            "<Return>",
            lambda event: self.attempt_login(),
        )

    def attempt_login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        if not username or not password:
            messagebox.showwarning(
                "Missing Information",
                "Please enter both username and "
                "password.",
            )
            return

        if verify_login(
            self.app.db, username, password
        ):
            self.app.current_user = username
            self.app.show_dashboard()
        else:
            messagebox.showerror(
                "Login Failed",
                "Invalid username or password.",
            )


def main():
    app = LibraryApp()
    app.protocol("WM_DELETE_WINDOW", app.on_close)
    app.mainloop()


if __name__ == "__main__":
    main()
