"""
gui/book_screen.py
--------------------
Screen for viewing, searching, adding, editing, and
deleting book records.
"""

import tkinter as tk
from tkinter import ttk, messagebox


class BookScreenFrame(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.book_manager = app.book_manager

        # ---- Header ----
        header = tk.Frame(self)
        header.pack(fill="x", padx=15, pady=10)
        tk.Button(
            header,
            text="< Back to Dashboard",
            command=self.app.show_dashboard,
        ).pack(side="left")
        tk.Label(
            header,
            text="Book Management",
            font=("Segoe UI", 14, "bold"),
        ).pack(side="left", padx=20)

        # ---- Search bar ----
        search_frame = tk.Frame(self)
        search_frame.pack(fill="x", padx=15, pady=5)
        tk.Label(
            search_frame,
            text="Search (Title/Author/Category):",
        ).pack(side="left")
        self.search_entry = ttk.Entry(
            search_frame, width=30
        )
        self.search_entry.pack(side="left", padx=8)
        ttk.Button(
            search_frame, text="Search",
            command=self.search_books,
        ).pack(side="left", padx=4)
        ttk.Button(
            search_frame, text="Show All",
            command=self.refresh_table,
        ).pack(side="left", padx=4)
        ttk.Button(
            search_frame, text="+ Add Book",
            command=self.open_add_dialog,
        ).pack(side="right")

        # ---- Table ----
        columns = (
            "book_id", "title", "author",
            "category", "available_qty",
            "total_qty",
        )
        headings = (
            "Book ID", "Title", "Author",
            "Category", "Available", "Total",
        )
        self.tree = ttk.Treeview(
            self, columns=columns, show="headings",
            height=15,
        )
        for col, head in zip(columns, headings):
            self.tree.heading(col, text=head)
            self.tree.column(col, width=120)
        self.tree.pack(
            fill="both", expand=True, padx=15, pady=10
        )

        # ---- Action buttons ----
        action_frame = tk.Frame(self)
        action_frame.pack(fill="x", padx=15, pady=5)
        ttk.Button(
            action_frame, text="Edit Selected",
            command=self.edit_selected,
        ).pack(side="left", padx=4)
        ttk.Button(
            action_frame,
            text="Delete Selected",
            command=self.delete_selected,
        ).pack(side="left", padx=4)

        self.refresh_table()

    def refresh_table(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for book in self.book_manager.get_all_books():
            self.tree.insert("", "end", values=(
                book["book_id"], book["title"],
                book["author"], book["category"],
                book["available_qty"],
                book["total_qty"],
            ))

    def search_books(self):
        keyword = self.search_entry.get().strip()
        for row in self.tree.get_children():
            self.tree.delete(row)
        if keyword:
            results = self.book_manager.search_books(
                keyword
            )
        else:
            results = self.book_manager.get_all_books()
        for book in results:
            self.tree.insert("", "end", values=(
                book["book_id"], book["title"],
                book["author"], book["category"],
                book["available_qty"],
                book["total_qty"],
            ))

    def get_selected_book_id(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showinfo(
                "No Selection",
                "Please select a book from the list "
                "first.",
            )
            return None
        return self.tree.item(
            selection[0]
        )["values"][0]

    def open_add_dialog(self):
        BookFormDialog(self, self.app, mode="add")

    def edit_selected(self):
        book_id = self.get_selected_book_id()
        if book_id:
            BookFormDialog(
                self, self.app, mode="edit",
                book_id=book_id,
            )

    def delete_selected(self):
        book_id = self.get_selected_book_id()
        if not book_id:
            return
        confirmed = messagebox.askyesno(
            "Confirm Delete",
            f"Delete book {book_id}? This cannot "
            "be undone.",
        )
        if confirmed:
            self.book_manager.delete_book(book_id)
            self.refresh_table()


class BookFormDialog(tk.Toplevel):
    """Popup form for adding or editing a book."""

    FIELDS = [
        "Book ID", "Title", "Author", "Publisher",
        "Category", "ISBN", "Price", "Quantity",
    ]

    def __init__(
        self, parent_screen, app, mode="add",
        book_id=None,
    ):
        super().__init__(parent_screen)
        self.parent_screen = parent_screen
        self.app = app
        self.mode = mode
        self.title(
            "Add New Book" if mode == "add"
            else "Edit Book"
        )
        self.geometry("380x420")
        self.entries = {}

        for i, field in enumerate(self.FIELDS):
            tk.Label(self, text=field + ":").grid(
                row=i, column=0, sticky="e",
                padx=10, pady=8,
            )
            entry = ttk.Entry(self, width=28)
            entry.grid(row=i, column=1, pady=8)
            self.entries[field] = entry

        if mode == "edit" and book_id:
            self.entries["Book ID"].insert(
                0, book_id
            )
            self.entries["Book ID"].config(
                state="disabled"
            )
            book = app.book_manager.get_book(book_id)
            if book:
                self.entries["Title"].insert(
                    0, book["title"]
                )
                self.entries["Author"].insert(
                    0, book["author"]
                )
                self.entries["Publisher"].insert(
                    0, book["publisher"] or ""
                )
                self.entries["Category"].insert(
                    0, book["category"] or ""
                )
                self.entries["ISBN"].insert(
                    0, book["isbn"] or ""
                )
                self.entries["Price"].insert(
                    0, str(book["price"])
                )
                self.entries["Quantity"].insert(
                    0, str(book["total_qty"])
                )

        ttk.Button(
            self, text="Save", command=self.save
        ).grid(
            row=len(self.FIELDS), column=0,
            columnspan=2, pady=20,
        )

    def save(self):
        values = {
            field: self.entries[field].get().strip()
            for field in self.FIELDS
        }

        if (
            not values["Book ID"]
            or not values["Title"]
        ):
            messagebox.showwarning(
                "Missing Data",
                "Book ID and Title are required.",
            )
            return

        try:
            price = (
                float(values["Price"])
                if values["Price"] else 0.0
            )
            qty = (
                int(values["Quantity"])
                if values["Quantity"] else 1
            )
        except ValueError:
            messagebox.showwarning(
                "Invalid Data",
                "Price must be a number and "
                "Quantity must be an integer.",
            )
            return

        if self.mode == "add":
            self.app.book_manager.add_book(
                values["Book ID"], values["Title"],
                values["Author"],
                values["Publisher"],
                values["Category"], values["ISBN"],
                price, qty,
            )
        else:
            self.app.book_manager.update_book(
                values["Book ID"], values["Title"],
                values["Author"],
                values["Publisher"],
                values["Category"], values["ISBN"],
                price, qty,
            )

        self.parent_screen.refresh_table()
        self.destroy()
