"""
transaction_manager.py
-----------------------
Business logic for issuing books, processing returns,
and calculating fines.

Business rules implemented here:
    - A member may not hold more than MAX_BOOKS books
      at the same time.
    - The loan period is DUE_PERIOD_DAYS days from the
      issue date.
    - The fine is FINE_PER_DAY rupees for every day a
      book is returned late.
"""

from datetime import date, timedelta

MAX_BOOKS = 3
DUE_PERIOD_DAYS = 14
FINE_PER_DAY = 5


class TransactionManager:
    def __init__(self, db, book_manager, member_manager):
        self.db = db
        self.book_manager = book_manager
        self.member_manager = member_manager

    def issue_book(self, book_id, member_id):
        """
        Issue a book to a member.
        Returns (success: bool, message: str).
        """
        eligible = (
            self.member_manager.is_eligible_to_borrow(
                member_id, MAX_BOOKS
            )
        )
        if not eligible:
            return False, (
                "Member is not eligible to borrow "
                "(inactive or already holding "
                f"{MAX_BOOKS} books)."
            )

        if not self.book_manager.is_available(book_id):
            return False, (
                "No copies of this book are "
                "currently available."
            )

        issue_date = date.today()
        due_date = issue_date + timedelta(
            days=DUE_PERIOD_DAYS
        )

        self.db.execute(
            """INSERT INTO ISSUE_RECORDS
               (book_id, member_id, issue_date,
                due_date)
               VALUES (?, ?, ?, ?)""",
            (
                book_id, member_id,
                issue_date.isoformat(),
                due_date.isoformat(),
            ),
        )
        self.db.execute(
            """UPDATE BOOKS
               SET available_qty = available_qty - 1
               WHERE book_id = ?""",
            (book_id,),
        )
        return True, (
            "Book issued successfully. "
            f"Due date: {due_date.isoformat()}"
        )

    def calculate_fine(self, due_date_str, return_date):
        """
        Return the fine for a book returned on
        return_date.
        """
        due_date = date.fromisoformat(due_date_str)
        days_late = (return_date - due_date).days
        if days_late > 0:
            return days_late * FINE_PER_DAY
        return 0

    def return_book(self, issue_id):
        """
        Process the return of a book given its
        issue_id.
        Returns (success, message, fine_amount).
        """
        record = self.db.fetchone(
            "SELECT * FROM ISSUE_RECORDS "
            "WHERE issue_id = ?",
            (issue_id,),
        )
        if record is None:
            return False, "Issue record not found.", 0

        if record["return_date"] is not None:
            return False, (
                "This book has already been "
                "returned."
            ), 0

        return_date = date.today()
        fine = self.calculate_fine(
            record["due_date"], return_date
        )

        self.db.execute(
            """UPDATE ISSUE_RECORDS
               SET return_date = ?, fine = ?
               WHERE issue_id = ?""",
            (
                return_date.isoformat(), fine,
                issue_id,
            ),
        )
        self.db.execute(
            """UPDATE BOOKS
               SET available_qty = available_qty + 1
               WHERE book_id = ?""",
            (record["book_id"],),
        )

        message = "Book returned successfully."
        if fine > 0:
            message += f" Fine due: \u20b9{fine}"
        return True, message, fine

    def get_issued_books(self):
        """
        All currently issued (not yet returned) books
        with member/book info.
        """
        return self.db.fetchall(
            """SELECT ir.issue_id, b.title,
                      m.name AS member_name,
                      ir.issue_date, ir.due_date
               FROM ISSUE_RECORDS ir
               JOIN BOOKS b
                 ON ir.book_id = b.book_id
               JOIN MEMBERS m
                 ON ir.member_id = m.member_id
               WHERE ir.return_date IS NULL
               ORDER BY ir.due_date"""
        )

    def get_overdue_books(self):
        """
        All issued books whose due date has passed
        and are not yet returned.
        """
        today = date.today().isoformat()
        return self.db.fetchall(
            """SELECT ir.issue_id, b.book_id, b.title,
                      m.name AS member_name,
                      ir.due_date
               FROM ISSUE_RECORDS ir
               JOIN BOOKS b
                 ON ir.book_id = b.book_id
               JOIN MEMBERS m
                 ON ir.member_id = m.member_id
               WHERE ir.return_date IS NULL
                 AND ir.due_date < ?
               ORDER BY ir.due_date""",
            (today,),
        )

    def get_member_history(self, member_id):
        """Full borrow/return history for one member."""
        return self.db.fetchall(
            """SELECT ir.issue_id, b.title,
                      ir.issue_date, ir.due_date,
                      ir.return_date, ir.fine
               FROM ISSUE_RECORDS ir
               JOIN BOOKS b
                 ON ir.book_id = b.book_id
               WHERE ir.member_id = ?
               ORDER BY ir.issue_date DESC""",
            (member_id,),
        )
