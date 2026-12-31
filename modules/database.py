
import sqlite3
import json
import os
from pathlib import Path

DATABASE_PATH = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "oceaneye.db"
)


class OceanEyeDatabase:

    def __init__(self, database_path=None):
        self.database_path = str(database_path or DATABASE_PATH)

        os.makedirs(
            os.path.dirname(os.path.abspath(self.database_path)),
            exist_ok=True
        )

        self.initialize_database()

    def connect(self):
        connection = sqlite3.connect(
            self.database_path,
            timeout=30
        )
        connection.row_factory = sqlite3.Row
        return connection

    def initialize_database(self):

        with self.connect() as connection:

            connection.execute("""
                CREATE TABLE IF NOT EXISTS analytics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    analysis_type TEXT NOT NULL,
                    total_detections INTEGER DEFAULT 0,
                    trash_detections INTEGER DEFAULT 0,
                    other_detections INTEGER DEFAULT 0,
                    class_counts TEXT,
                    pollution_screening TEXT
                )
            """)

            connection.execute("""
                CREATE TABLE IF NOT EXISTS history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    analysis_type TEXT NOT NULL,
                    total_detections INTEGER DEFAULT 0,
                    trash_detections INTEGER DEFAULT 0,
                    other_detections INTEGER DEFAULT 0,
                    class_counts TEXT,
                    pollution_screening TEXT,
                    report_data TEXT
                )
            """)

            # Additive migration for databases created previously.
            history_columns = {
                column["name"]
                for column in connection.execute(
                    "PRAGMA table_info(history)"
                ).fetchall()
            }

            if "report_data" not in history_columns:
                connection.execute("""
                    ALTER TABLE history
                    ADD COLUMN report_data TEXT
                """)

            connection.execute("""
                CREATE TABLE IF NOT EXISTS locations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    location_name TEXT DEFAULT '',
                    latitude REAL NOT NULL,
                    longitude REAL NOT NULL,
                    analysis_type TEXT NOT NULL,
                    trash_detections INTEGER DEFAULT 0,
                    timestamp TEXT NOT NULL,
                    description TEXT DEFAULT '',
                    screening_level TEXT DEFAULT ''
                )
            """)

            # Additive migration for older location tables.
            location_columns = {
                column["name"]
                for column in connection.execute(
                    "PRAGMA table_info(locations)"
                ).fetchall()
            }

            if "screening_level" not in location_columns:
                connection.execute("""
                    ALTER TABLE locations
                    ADD COLUMN screening_level TEXT DEFAULT ''
                """)

    @staticmethod
    def decode_record(record):

        result = dict(record)

        for key in [
            "class_counts",
            "pollution_screening",
            "report_data"
        ]:
            value = result.get(key)

            if value:
                try:
                    result[key] = json.loads(value)
                except (TypeError, ValueError, json.JSONDecodeError):
                    result[key] = None
            elif key == "report_data":
                result[key] = None

        return result


print("Portable OceanEye AI database module loaded.")
