"""
OceanEye AI - Persistent Geographical Mapping Module
"""

from datetime import datetime
from modules.database import OceanEyeDatabase


class MappingManager:

    def __init__(self, database=None):
        self.database = database or OceanEyeDatabase()

    @property
    def locations(self):
        return self.get_locations()

    def add_location(
        self,
        latitude,
        longitude,
        analysis_type,
        trash_detections,
        location_name="",
        description="",
        screening_level=""
    ):

        latitude = float(latitude)
        longitude = float(longitude)
        trash_detections = int(trash_detections)

        if not -90 <= latitude <= 90:
            raise ValueError("Invalid latitude.")

        if not -180 <= longitude <= 180:
            raise ValueError("Invalid longitude.")

        if analysis_type not in ["image", "video"]:
            raise ValueError("Invalid analysis type.")

        if trash_detections < 0:
            raise ValueError("Trash detections cannot be negative.")

        record = {
            "location_name": location_name,
            "latitude": latitude,
            "longitude": longitude,
            "analysis_type": analysis_type,
            "trash_detections": trash_detections,
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "description": description,
            "screening_level": screening_level
        }

        with self.database.connect() as connection:
            cursor = connection.execute("""
                INSERT INTO locations (
                    location_name, latitude, longitude,
                    analysis_type, trash_detections,
                    timestamp, description, screening_level
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                record["location_name"],
                record["latitude"],
                record["longitude"],
                record["analysis_type"],
                record["trash_detections"],
                record["timestamp"],
                record["description"],
                record["screening_level"]
            ))

            record["id"] = cursor.lastrowid

        return record

    def get_locations(self):
        with self.database.connect() as connection:
            rows = connection.execute("""
                SELECT * FROM locations ORDER BY timestamp DESC
            """).fetchall()

        return [dict(row) for row in rows]

    def get_location(self, location_id):
        with self.database.connect() as connection:
            row = connection.execute(
                "SELECT * FROM locations WHERE id = ?",
                (int(location_id),)
            ).fetchone()

        return dict(row) if row else None

    def get_map_data(self):
        return [
            {
                "latitude": item["latitude"],
                "longitude": item["longitude"],
                "location_name": item["location_name"],
                "trash_detections": item["trash_detections"],
                "analysis_type": item["analysis_type"],
                "timestamp": item["timestamp"],
                "description": item.get("description", ""),
                "screening_level": item.get("screening_level", "")
            }
            for item in self.get_locations()
        ]

    def update_location(self, location_id, **updates):

        allowed = {
            "location_name",
            "latitude",
            "longitude",
            "analysis_type",
            "trash_detections",
            "description",
            "screening_level"
        }

        updates = {
            key: value
            for key, value in updates.items()
            if key in allowed
        }

        if not updates:
            return False

        if "latitude" in updates:
            updates["latitude"] = float(updates["latitude"])
            if not -90 <= updates["latitude"] <= 90:
                raise ValueError("Invalid latitude.")

        if "longitude" in updates:
            updates["longitude"] = float(updates["longitude"])
            if not -180 <= updates["longitude"] <= 180:
                raise ValueError("Invalid longitude.")

        if "analysis_type" in updates:
            if updates["analysis_type"] not in ["image", "video"]:
                raise ValueError("Invalid analysis type.")

        if "trash_detections" in updates:
            updates["trash_detections"] = int(
                updates["trash_detections"]
            )
            if updates["trash_detections"] < 0:
                raise ValueError("Trash detections cannot be negative.")

        assignments = ", ".join(
            f"{key} = ?" for key in updates
        )

        values = list(updates.values()) + [int(location_id)]

        with self.database.connect() as connection:
            cursor = connection.execute(
                f"UPDATE locations SET {assignments} WHERE id = ?",
                values
            )

        return cursor.rowcount > 0

    def delete_location(self, location_id):
        with self.database.connect() as connection:
            cursor = connection.execute(
                "DELETE FROM locations WHERE id = ?",
                (int(location_id),)
            )

        return cursor.rowcount > 0

    def get_filtered_locations(
        self,
        analysis_type=None,
        screening_level=None,
        start_date=None,
        end_date=None
    ):

        locations = self.get_locations()
        filtered = []

        for item in locations:

            timestamp = datetime.fromisoformat(item["timestamp"])

            if analysis_type and analysis_type != "All":
                if item["analysis_type"] != analysis_type.lower():
                    continue

            if screening_level and screening_level != "All":
                if item.get("screening_level", "") != screening_level:
                    continue

            if start_date and timestamp.date() < start_date:
                continue

            if end_date and timestamp.date() > end_date:
                continue

            filtered.append(item)

        return filtered

    def clear_locations(self):
        with self.database.connect() as connection:
            connection.execute("DELETE FROM locations")

        return "Locations cleared."


print("Persistent OceanEye AI mapping module loaded.")
