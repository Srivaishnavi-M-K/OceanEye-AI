
import json
import math
from datetime import datetime

from modules.database import OceanEyeDatabase


class HistoryManager:

    # Only report-relevant fields are saved.
    # Original images, annotated images, video files and
    # other large binary data are deliberately excluded.

    REPORT_FIELDS = {
        "total_detections",
        "trash_count",
        "other_count",
        "trash_detections",
        "other_detections",
        "detections",
        "detection_records",
        "class_counts",
        "pollution_screening",
        "confidence_threshold",
        "frames_processed",
        "total_frames",
        "frame_interval",
        "duration",
        "width",
        "height",
        "resolution",
        "fps",
        "processing_time",
        "output_codec",
        "unique_ids",
        "unique_track_ids",
        "estimated_unique_trash",
        "unique_trash",
        "tracked_detections",
        "untracked_detections",
        "removed_detections",
        "removed_trash_detections",
        "removed_other_detections",
        "detection_mode",
        "track_ids",
        "screening_level"
    }

    def __init__(self, database=None):
        self.database = database or OceanEyeDatabase()

    @property
    def history(self):
        return self.get_history()

    @staticmethod
    def make_json_safe(value):
        """Convert supported values into JSON-serializable data."""

        if value is None or isinstance(value, (str, bool, int)):
            return value

        if isinstance(value, float):
            return value if math.isfinite(value) else None

        if isinstance(value, dict):
            return {
                str(key): HistoryManager.make_json_safe(item)
                for key, item in value.items()
            }

        if isinstance(value, (list, tuple, set)):
            return [
                HistoryManager.make_json_safe(item)
                for item in value
            ]

        # Handle NumPy scalar values.
        if hasattr(value, "item"):
            try:
                return HistoryManager.make_json_safe(value.item())
            except (ValueError, TypeError):
                pass

        # Handle NumPy arrays.
        if hasattr(value, "tolist"):
            try:
                return HistoryManager.make_json_safe(value.tolist())
            except (ValueError, TypeError):
                pass

        # Do not serialize unknown objects or binary data.
        return None

    @classmethod
    def create_report_snapshot(cls, analysis_type, results):

        snapshot = {
            "analysis_type": analysis_type,
            "report_version": 1
        }

        for key in cls.REPORT_FIELDS:
            if key in results:
                snapshot[key] = cls.make_json_safe(results[key])

        return snapshot

    def add_record(self, analysis_type, results):

        if analysis_type not in ["image", "video"]:
            raise ValueError(
                "analysis_type must be 'image' or 'video'."
            )

        if not isinstance(results, dict):
            raise TypeError("results must be a dictionary.")

        trash_count = (
            results.get("trash_count", 0)
            if analysis_type == "image"
            else results.get("trash_detections", 0)
        )

        other_count = (
            results.get("other_count", 0)
            if analysis_type == "image"
            else results.get("other_detections", 0)
        )

        timestamp = datetime.now().isoformat(timespec="seconds")

        snapshot = self.create_report_snapshot(
            analysis_type,
            results
        )

        report_json = json.dumps(
            snapshot,
            ensure_ascii=False
        )

        record = {
            "timestamp": timestamp,
            "analysis_type": analysis_type,
            "total_detections": int(
                results.get("total_detections", 0) or 0
            ),
            "trash_detections": int(trash_count or 0),
            "other_detections": int(other_count or 0),
            "class_counts": json.dumps(
                self.make_json_safe(
                    results.get("class_counts", {})
                )
            ),
            "pollution_screening": json.dumps(
                self.make_json_safe(
                    results.get("pollution_screening", {})
                )
            ),
            "report_data": report_json
        }

        with self.database.connect() as connection:

            cursor = connection.execute("""
                INSERT INTO history (
                    timestamp,
                    analysis_type,
                    total_detections,
                    trash_detections,
                    other_detections,
                    class_counts,
                    pollution_screening,
                    report_data
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                record["timestamp"],
                record["analysis_type"],
                record["total_detections"],
                record["trash_detections"],
                record["other_detections"],
                record["class_counts"],
                record["pollution_screening"],
                record["report_data"]
            ))

            record["id"] = cursor.lastrowid

        record["class_counts"] = json.loads(record["class_counts"])
        record["pollution_screening"] = json.loads(
            record["pollution_screening"]
        )
        record["report_data"] = snapshot

        return record

    def get_history(self):

        with self.database.connect() as connection:

            rows = connection.execute("""
                SELECT *
                FROM history
                ORDER BY timestamp DESC, id DESC
            """).fetchall()

        return [
            self.database.decode_record(row)
            for row in rows
        ]

    def get_record(self, record_id):

        with self.database.connect() as connection:

            row = connection.execute("""
                SELECT *
                FROM history
                WHERE id = ?
            """, (record_id,)).fetchone()

        if row is None:
            return None

        return self.database.decode_record(row)

    def delete_record(self, record_id):

        with self.database.connect() as connection:

            cursor = connection.execute("""
                DELETE FROM history
                WHERE id = ?
            """, (record_id,))

        return cursor.rowcount > 0

    def get_summary(self):

        records = self.get_history()

        return {
            "total_analyses": len(records),
            "image_analyses": sum(
                record["analysis_type"] == "image"
                for record in records
            ),
            "video_analyses": sum(
                record["analysis_type"] == "video"
                for record in records
            ),
            "total_detections": sum(
                record.get("total_detections", 0)
                for record in records
            ),
            "trash_detections": sum(
                record.get("trash_detections", 0)
                for record in records
            ),
            "other_detections": sum(
                record.get("other_detections", 0)
                for record in records
            )
        }

    def clear_history(self):

        with self.database.connect() as connection:
            connection.execute("DELETE FROM history")


print("OceanEye AI history manager loaded.")
