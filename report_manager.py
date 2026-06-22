"""
report_manager.py
-------------------
Generates the four standard reports used by the
library staff: all books, currently issued books,
overdue books, and a member's history.
"""

from datetime import date as date_cls


class ReportManager:
    def __init__(self, db, transaction_manager):
        self.db = db
        self.transaction_manager = transaction_manager

    def all_books_report(self):
        return self.db.fetchall(
            """SELECT book_id, title, author,
                      category, available_qty,
                      total_qty
               FROM BOOKS ORDER BY title"""
        )

    def issued_books_report(self):
        return self.transaction_manager.get_issued_books()

    def overdue_books_report(self):
        tm = self.transaction_manager
        rows = tm.get_overdue_books()
        today = date_cls.today()
        result = []
        for row in rows:
            due = row["due_date"]
            due_date_obj = date_cls.fromisoformat(due)
            days_late = (today - due_date_obj).days
            fine = days_late * 5
            result.append({
                "book_id": row["book_id"],
                "title": row["title"],
                "member_name": row["member_name"],
                "due_date": due,
                "days_late": days_late,
                "fine": fine,
            })
        return result

    def member_history_report(self, member_id):
        tm = self.transaction_manager
        return tm.get_member_history(member_id)
