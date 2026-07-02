import sqlite3
from datetime import datetime
from typing import List, Optional

from models import ManuscriptRecord, ActivityLog

class ManuscriptDatabase:
    def __init__(self, filename: str = "database.db"):
        self.connection = sqlite3.connect(filename)
        self.connection.row_factory = sqlite3.Row
        self.init_db()

    def init_db(self) -> None:
        cursor = self.connection.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS manuscripts (
                tracking_id INTEGER PRIMARY KEY AUTOINCREMENT,
                manuscript_title TEXT NOT NULL,
                researchers TEXT NOT NULL,
                course TEXT NOT NULL DEFAULT '',
                date_received TEXT NOT NULL,
                time_received TEXT NOT NULL,
                received_by TEXT NOT NULL
            )
            """
        )
        self.ensure_schema(cursor)
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS activity_log (
                log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                action TEXT NOT NULL,
                affected_manuscript TEXT,
                previous_value TEXT,
                updated_value TEXT,
                timestamp TEXT NOT NULL
            )
            """
        )
        self.connection.commit()
        self.load_sample_data()

    def load_sample_data(self) -> None:
        cursor = self.connection.cursor()
        cursor.execute("SELECT COUNT(*) FROM manuscripts")
        count = cursor.fetchone()[0]
        if count == 0:
            records = [
                ("Effects of Green Growth", "Juan Dela Cruz", "MAED: Educational Management", "2026-06-25", "10:20", "Maria Santos"),
                ("Evaluation of E-learning", "Ana Perez", "MAED: English", "2026-06-26", "11:40", "Jose Ramos"),
                ("Renewable Energy Models", "Rizal Tan", "Doctor of Education: Educational Management", "2026-06-28", "09:15", "Liza Reyes"),
            ]
            cursor.executemany(
                """
                INSERT INTO manuscripts (
                    manuscript_title, researchers, course, date_received, time_received, received_by
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                records,
            )
            self.connection.commit()

            self.add_activity_log("system", "Seeded sample manuscript records", None, None, None)

    def add_activity_log(
        self,
        username: str,
        action: str,
        affected_manuscript: Optional[str],
        previous_value: Optional[str],
        updated_value: Optional[str],
    ) -> None:
        cursor = self.connection.cursor()
        cursor.execute(
            "INSERT INTO activity_log (username, action, affected_manuscript, previous_value, updated_value, timestamp) VALUES (?, ?, ?, ?, ?, ?)",
            (username, action, affected_manuscript, previous_value, updated_value, datetime.now().isoformat(timespec="seconds")),
        )
        self.connection.commit()

    def get_all_records(self) -> List[ManuscriptRecord]:
        cursor = self.connection.cursor()
        cursor.execute("SELECT * FROM manuscripts ORDER BY date_received DESC, time_received DESC")
        return [self._row_to_record(row) for row in cursor.fetchall()]

    def get_record_by_id(self, tracking_id: int) -> Optional[ManuscriptRecord]:
        cursor = self.connection.cursor()
        cursor.execute("SELECT * FROM manuscripts WHERE tracking_id = ?", (tracking_id,))
        row = cursor.fetchone()
        return self._row_to_record(row) if row else None

    def search_records(self, query: str) -> List[ManuscriptRecord]:
        sql = "SELECT * FROM manuscripts WHERE tracking_id LIKE ? OR manuscript_title LIKE ? OR researchers LIKE ? OR course LIKE ? OR date_received LIKE ? ORDER BY date_received DESC, time_received DESC"
        param = f"%{query}%"
        cursor = self.connection.cursor()
        cursor.execute(sql, (param, param, param, param, param))
        return [self._row_to_record(row) for row in cursor.fetchall()]

    def get_summary(self) -> dict:
        cursor = self.connection.cursor()
        cursor.execute("SELECT COUNT(*) FROM manuscripts")
        total = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(DISTINCT course) FROM manuscripts")
        courses = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM manuscripts")
        recent = min(total, 3)
        return {"total": total, "courses": courses, "recent": recent}

    def get_recent_submissions(self, limit: int = 3) -> List[ManuscriptRecord]:
        cursor = self.connection.cursor()
        cursor.execute("SELECT * FROM manuscripts ORDER BY date_received DESC, time_received DESC LIMIT ?", (limit,))
        return [self._row_to_record(row) for row in cursor.fetchall()]

    def get_activity_logs(self) -> List[ActivityLog]:
        cursor = self.connection.cursor()
        cursor.execute("SELECT * FROM activity_log ORDER BY timestamp DESC LIMIT 50")
        return [self._row_to_log(row) for row in cursor.fetchall()]

    def ensure_schema(self, cursor: sqlite3.Cursor) -> None:
        cursor.execute("PRAGMA table_info(manuscripts)")
        columns = [row[1] for row in cursor.fetchall()]

        if not columns:
            return

        if "course" not in columns:
            cursor.execute("ALTER TABLE manuscripts ADD COLUMN course TEXT NOT NULL DEFAULT ''")
            self.connection.commit()
            columns.append("course")

        legacy_columns = {"cvi_result", "form_vi", "proceedings", "manuscript_copy"}
        if legacy_columns.intersection(columns) or "status" in columns:
            cursor.execute("DROP TABLE IF EXISTS manuscripts_new")
            cursor.execute(
                """
                CREATE TABLE manuscripts_new (
                    tracking_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    manuscript_title TEXT NOT NULL,
                    researchers TEXT NOT NULL,
                    course TEXT NOT NULL DEFAULT '',
                    date_received TEXT NOT NULL,
                    time_received TEXT NOT NULL,
                    received_by TEXT NOT NULL
                )
                """
            )
            select_course = "course" if "course" in columns else "'' AS course"
            cursor.execute(
                f"INSERT INTO manuscripts_new (tracking_id, manuscript_title, researchers, course, date_received, time_received, received_by) "
                f"SELECT tracking_id, manuscript_title, researchers, {select_course}, date_received, time_received, received_by FROM manuscripts"
            )
            cursor.execute("DROP TABLE manuscripts")
            cursor.execute("ALTER TABLE manuscripts_new RENAME TO manuscripts")
            self.connection.commit()

    def add_record(self, record: ManuscriptRecord) -> int:
        cursor = self.connection.cursor()
        cursor.execute(
            """
            INSERT INTO manuscripts (
                manuscript_title, researchers, course, date_received, time_received, received_by
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                record.manuscript_title,
                record.researchers,
                record.course,
                record.date_received,
                record.time_received,
                record.received_by,
            ),
        )
        self.connection.commit()
        tracking_id = cursor.lastrowid
        self.add_activity_log(
            "system",
            "Added manuscript record",
            str(tracking_id),
            None,
            f"Title: {record.manuscript_title} | Course: {record.course}",
        )
        return tracking_id

    def update_record(self, record: ManuscriptRecord) -> None:
        previous = self.get_record_by_id(record.tracking_id)
        cursor = self.connection.cursor()
        cursor.execute(
            """
            UPDATE manuscripts
            SET manuscript_title = ?, researchers = ?, course = ?, date_received = ?, time_received = ?, received_by = ?
            WHERE tracking_id = ?
            """,
            (
                record.manuscript_title,
                record.researchers,
                record.course,
                record.date_received,
                record.time_received,
                record.received_by,
                record.tracking_id,
            ),
        )
        self.connection.commit()
        if previous is not None:
            changes = []
            if previous.manuscript_title != record.manuscript_title:
                changes.append(f"title: {previous.manuscript_title} → {record.manuscript_title}")
            if previous.researchers != record.researchers:
                changes.append(f"researchers: {previous.researchers} → {record.researchers}")
            if previous.course != record.course:
                changes.append(f"course: {previous.course} → {record.course}")
            if previous.date_received != record.date_received:
                changes.append(f"date: {previous.date_received} → {record.date_received}")
            if previous.time_received != record.time_received:
                changes.append(f"time: {previous.time_received} → {record.time_received}")
            if previous.received_by != record.received_by:
                changes.append(f"received by: {previous.received_by} → {record.received_by}")
            action = (
                "Updated manuscript record: " + "; ".join(changes)
                if changes
                else "Updated manuscript record"
            )
            previous_value = (
                f"Title: {previous.manuscript_title} | Course: {previous.course} | Received By: {previous.received_by}"
            )
            updated_value = (
                f"Title: {record.manuscript_title} | Course: {record.course} | Received By: {record.received_by}"
            )
        else:
            action = "Updated manuscript record"
            previous_value = None
            updated_value = f"Title: {record.manuscript_title} | Course: {record.course}"
        self.add_activity_log("system", action, str(record.tracking_id), previous_value, updated_value)

    def delete_record(self, tracking_id: int) -> None:
        cursor = self.connection.cursor()
        cursor.execute("DELETE FROM manuscripts WHERE tracking_id = ?", (tracking_id,))
        self.connection.commit()
        self.add_activity_log(
            "system",
            "Deleted manuscript record",
            str(tracking_id),
            None,
            None,
        )

    def _row_to_record(self, row: sqlite3.Row) -> ManuscriptRecord:
        return ManuscriptRecord(
            tracking_id=row["tracking_id"],
            manuscript_title=row["manuscript_title"],
            researchers=row["researchers"],
            course=row["course"],
            date_received=row["date_received"],
            time_received=row["time_received"],
            received_by=row["received_by"],
        )

    def _row_to_log(self, row: sqlite3.Row) -> ActivityLog:
        return ActivityLog(
            log_id=row["log_id"],
            username=row["username"],
            action=row["action"],
            affected_manuscript=row["affected_manuscript"],
            previous_value=row["previous_value"],
            updated_value=row["updated_value"],
            timestamp=row["timestamp"],
        )
