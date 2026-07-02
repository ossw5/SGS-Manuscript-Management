from dataclasses import dataclass
from datetime import datetime
from typing import Optional

COURSE_OPTIONS = [
    "MAED: Educational Management",
    "MAED: Elementary Education",
    "MAED: English",
    "MAED: Filipino",
    "MAED: Mathematics",
    "MAED: Science",
    "Master of Management: Human Resource Management",
    "Doctor of Management: Human Resource Management",
    "Doctor of Education: Educational Management",
]

@dataclass
class ManuscriptRecord:
    tracking_id: int
    manuscript_title: str
    researchers: str
    course: str
    date_received: str
    time_received: str
    received_by: str

@dataclass
class ActivityLog:
    log_id: int
    username: str
    action: str
    affected_manuscript: Optional[str]
    previous_value: Optional[str]
    updated_value: Optional[str]
    timestamp: str

@dataclass
class ActivityLog:
    log_id: int
    username: str
    action: str
    affected_manuscript: Optional[str]
    previous_value: Optional[str]
    updated_value: Optional[str]
    timestamp: str
