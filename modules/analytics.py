"""
OceanEye AI - Persistent Analytics Module
"""

from collections import Counter
from datetime import datetime
import json

from modules.database import OceanEyeDatabase


class AnalyticsManager:

    def __init__(self, database=None):
        self.database = database or OceanEyeDatabase()

    @property
    def history(self):
        return self.get_history()

    def add_analysis(self, analysis_type, results):
        if analysis_type not in ["image", "video"]:
            raise ValueError("Analysis type must be image or video.")

        record = {
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "analysis_type": analysis_type,
            "total_detections": int(results.get("total_detections", 0)),
            "trash_detections": int(
                results.get("trash_detections", 0)
                if analysis_type == "video"
                else results.get("trash_count", 0)
            ),
            "other_detections": int(
                results.get("other_detections", 0)
                if analysis_type == "video"
                else results.get("other_count", 0)
            ),
            "class_counts": dict(results.get("class_counts", {})),
            "pollution_screening": results.get("pollution_screening", {})
        }

        with self.database.connect() as connection:
            cursor = connection.execute("""
                INSERT INTO analytics (
                    timestamp, analysis_type, total_detections,
                    trash_detections, other_detections,
                    class_counts, pollution_screening
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                record["timestamp"],
                record["analysis_type"],
                record["total_detections"],
                record["trash_detections"],
                record["other_detections"],
                json.dumps(record["class_counts"]),
                json.dumps(record["pollution_screening"])
            ))

            record["id"] = cursor.lastrowid

        return record

    def get_history(self):
        with self.database.connect() as connection:
            rows = connection.execute("""
                SELECT * FROM analytics ORDER BY timestamp DESC
            """).fetchall()

        return [
            self.database.decode_record(row)
            for row in rows
        ]

    def get_summary(self):
        records = self.get_history()

        image_analyses = [
            item for item in records
            if item["analysis_type"] == "image"
        ]

        video_analyses = [
            item for item in records
            if item["analysis_type"] == "video"
        ]

        category_counts = Counter()
        screening_counts = Counter()

        for item in records:
            category_counts.update(item.get("class_counts") or {})

            screening = item.get("pollution_screening") or {}

            if isinstance(screening, dict):
                level = screening.get("level")
                if level:
                    screening_counts[level] += 1
            elif isinstance(screening, str) and screening:
                screening_counts[screening] += 1

        total_trash = sum(
            item["trash_detections"] for item in records
        )
        total_detections = sum(
            item["total_detections"] for item in records
        )

        return {
            "total_analyses": len(records),
            "image_analyses": len(image_analyses),
            "video_analyses": len(video_analyses),
            "total_detections": total_detections,
            "total_trash_detections": total_trash,
            "total_other_detections": total_detections - total_trash,
            "category_distribution": dict(category_counts),
            "screening_distribution": dict(screening_counts)
        }

    def clear_history(self):
        with self.database.connect() as connection:
            connection.execute("DELETE FROM analytics")


print("Persistent OceanEye AI analytics module loaded.")
