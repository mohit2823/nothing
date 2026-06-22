"""
member_manager.py
------------------
Business logic for registering, updating,
deactivating, and listing members.
"""

from datetime import date


class MemberManager:
    def __init__(self, db):
        self.db = db

    def add_member(
        self, member_id, name, address, phone, email
    ):
        self.db.execute(
            """INSERT INTO MEMBERS
               (member_id, name, address, phone,
                email, membership_date, status)
               VALUES (?, ?, ?, ?, ?, ?, 'Active')""",
            (
                member_id, name, address, phone, email,
                date.today().isoformat(),
            ),
        )

    def update_member(
        self, member_id, name, address, phone, email
    ):
        self.db.execute(
            """UPDATE MEMBERS SET name=?, address=?,
               phone=?, email=? WHERE member_id=?""",
            (name, address, phone, email, member_id),
        )

    def deactivate_member(self, member_id):
        self.db.execute(
            """UPDATE MEMBERS SET status = 'Inactive'
               WHERE member_id = ?""",
            (member_id,),
        )

    def delete_member(self, member_id):
        self.db.execute(
            "DELETE FROM MEMBERS WHERE member_id = ?",
            (member_id,),
        )

    def get_member(self, member_id):
        return self.db.fetchone(
            "SELECT * FROM MEMBERS "
            "WHERE member_id = ?",
            (member_id,),
        )

    def get_all_members(self):
        return self.db.fetchall(
            "SELECT * FROM MEMBERS ORDER BY name"
        )

    def count_active_issues(self, member_id):
        """
        Number of books currently issued to this
        member (not yet returned).
        """
        row = self.db.fetchone(
            """SELECT COUNT(*) AS cnt
               FROM ISSUE_RECORDS
               WHERE member_id = ?
                 AND return_date IS NULL""",
            (member_id,),
        )
        return row["cnt"] if row else 0

    def is_eligible_to_borrow(
        self, member_id, max_books=3
    ):
        """
        A member can borrow only if Active and
        currently holding fewer than max_books.
        """
        member = self.get_member(member_id)
        if member is None:
            return False
        if member["status"] != "Active":
            return False
        active = self.count_active_issues(member_id)
        return active < max_books
