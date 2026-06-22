"""
gui/member_screen.py
----------------------
Screen for registering, editing, deactivating, and
listing members.
"""

import tkinter as tk
from tkinter import ttk, messagebox


class MemberScreenFrame(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.member_manager = app.member_manager

        header = tk.Frame(self)
        header.pack(fill="x", padx=15, pady=10)
        tk.Button(
            header,
            text="< Back to Dashboard",
            command=self.app.show_dashboard,
        ).pack(side="left")
        tk.Label(
            header,
            text="Member Management",
            font=("Segoe UI", 14, "bold"),
        ).pack(side="left", padx=20)
        ttk.Button(
            header, text="+ Add Member",
            command=self.open_add_dialog,
        ).pack(side="right")

        columns = (
            "member_id", "name", "phone",
            "email", "status",
        )
        headings = (
            "Member ID", "Name", "Phone",
            "Email", "Status",
        )
        self.tree = ttk.Treeview(
            self, columns=columns, show="headings",
            height=15,
        )
        for col, head in zip(columns, headings):
            self.tree.heading(col, text=head)
            self.tree.column(col, width=140)
        self.tree.pack(
            fill="both", expand=True, padx=15, pady=10
        )

        action_frame = tk.Frame(self)
        action_frame.pack(fill="x", padx=15, pady=5)
        ttk.Button(
            action_frame, text="Edit Selected",
            command=self.edit_selected,
        ).pack(side="left", padx=4)
        ttk.Button(
            action_frame,
            text="Deactivate Selected",
            command=self.deactivate_selected,
        ).pack(side="left", padx=4)

        self.refresh_table()

    def refresh_table(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        members = self.member_manager.get_all_members()
        for member in members:
            self.tree.insert("", "end", values=(
                member["member_id"], member["name"],
                member["phone"], member["email"],
                member["status"],
            ))

    def get_selected_member_id(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showinfo(
                "No Selection",
                "Please select a member from the "
                "list first.",
            )
            return None
        return self.tree.item(
            selection[0]
        )["values"][0]

    def open_add_dialog(self):
        MemberFormDialog(self, self.app, mode="add")

    def edit_selected(self):
        member_id = self.get_selected_member_id()
        if member_id:
            MemberFormDialog(
                self, self.app, mode="edit",
                member_id=member_id,
            )

    def deactivate_selected(self):
        member_id = self.get_selected_member_id()
        if not member_id:
            return
        confirmed = messagebox.askyesno(
            "Confirm",
            f"Deactivate membership for "
            f"{member_id}?",
        )
        if confirmed:
            self.member_manager.deactivate_member(
                member_id
            )
            self.refresh_table()


class MemberFormDialog(tk.Toplevel):
    FIELDS = [
        "Member ID", "Name", "Address",
        "Phone", "Email",
    ]

    def __init__(
        self, parent_screen, app, mode="add",
        member_id=None,
    ):
        super().__init__(parent_screen)
        self.parent_screen = parent_screen
        self.app = app
        self.mode = mode
        self.title(
            "Add New Member" if mode == "add"
            else "Edit Member"
        )
        self.geometry("360x320")
        self.entries = {}

        for i, field in enumerate(self.FIELDS):
            tk.Label(self, text=field + ":").grid(
                row=i, column=0, sticky="e",
                padx=10, pady=8,
            )
            entry = ttk.Entry(self, width=28)
            entry.grid(row=i, column=1, pady=8)
            self.entries[field] = entry

        if mode == "edit" and member_id:
            self.entries["Member ID"].insert(
                0, member_id
            )
            self.entries["Member ID"].config(
                state="disabled"
            )
            member = app.member_manager.get_member(
                member_id
            )
            if member:
                self.entries["Name"].insert(
                    0, member["name"]
                )
                self.entries["Address"].insert(
                    0, member["address"] or ""
                )
                self.entries["Phone"].insert(
                    0, member["phone"] or ""
                )
                self.entries["Email"].insert(
                    0, member["email"] or ""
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
            not values["Member ID"]
            or not values["Name"]
        ):
            messagebox.showwarning(
                "Missing Data",
                "Member ID and Name are required.",
            )
            return

        if self.mode == "add":
            self.app.member_manager.add_member(
                values["Member ID"], values["Name"],
                values["Address"], values["Phone"],
                values["Email"],
            )
        else:
            self.app.member_manager.update_member(
                values["Member ID"], values["Name"],
                values["Address"], values["Phone"],
                values["Email"],
            )

        self.parent_screen.refresh_table()
        self.destroy()
