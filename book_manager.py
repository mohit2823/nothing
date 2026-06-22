"""
book_manager.py
----------------
Business logic for adding, updating, deleting,
searching, and listing books.
"""


class BookManager:
    def __init__(self, db):
        self.db = db

    def add_book(
        self, book_id, title, author, publisher,
        category, isbn, price, qty,
    ):
        """
        Insert a new book record. total_qty and
        available_qty start equal.
        """
        self.db.execute(
            """INSERT INTO BOOKS
               (book_id, title, author, publisher,
                category, isbn, price, total_qty,
                available_qty)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                book_id, title, author, publisher,
                category, isbn, price, qty, qty,
            ),
        )

    def update_book(
        self, book_id, title, author, publisher,
        category, isbn, price, total_qty,
    ):
        """
        Update book details. available_qty is adjusted
        to preserve the number of copies already issued
        (total_qty - currently_issued).
        """
        issued = self.count_issued_copies(book_id)
        new_available = max(total_qty - issued, 0)
        self.db.execute(
            """UPDATE BOOKS SET title=?, author=?,
               publisher=?, category=?, isbn=?,
               price=?, total_qty=?, available_qty=?
               WHERE book_id=?""",
            (
                title, author, publisher, category,
                isbn, price, total_qty, new_available,
                book_id,
            ),
        )

    def delete_book(self, book_id):
        self.db.execute(
            "DELETE FROM BOOKS WHERE book_id = ?",
            (book_id,),
        )

    def count_issued_copies(self, book_id):
        row = self.db.fetchone(
            """SELECT COUNT(*) AS cnt
               FROM ISSUE_RECORDS
               WHERE book_id = ?
                 AND return_date IS NULL""",
            (book_id,),
        )
        return row["cnt"] if row else 0

    def get_book(self, book_id):
        return self.db.fetchone(
            "SELECT * FROM BOOKS WHERE book_id = ?",
            (book_id,),
        )

    def get_all_books(self):
        return self.db.fetchall(
            "SELECT * FROM BOOKS ORDER BY title"
        )

    def search_books(self, keyword):
        """
        Search by title, author, or category
        (case-insensitive partial match).
        """
        like = f"%{keyword}%"
        return self.db.fetchall(
            """SELECT * FROM BOOKS
               WHERE title LIKE ?
                  OR author LIKE ?
                  OR category LIKE ?
               ORDER BY title""",
            (like, like, like),
        )

    def is_available(self, book_id):
        book = self.get_book(book_id)
        if book is None:
            return False
        return book["available_qty"] > 0
