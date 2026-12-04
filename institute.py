"""Institute operations and business rules."""

from datetime import datetime
import math

from models import Result, Student, Subject


class Institute:
    def __init__(self, storage):
        self.storage = storage
        self.students = {}
        self.subjects = {}
        self.marks = {}
        self.attendance = {}
        self._load_data()

    def _load_data(self):
        for row in self.storage.load("students"):
            student = Student(
                row["student_id"], row["name"], row["course"],
                row["year"], row["contact"]
            )
            if not student.student_id or student.student_id in self.students:
                raise ValueError(f"Invalid or duplicate student ID: {student.student_id}")
            self.students[student.student_id] = student

        for row in self.storage.load("subjects"):
            subject = Subject(
                row["subject_id"], row["subject_name"], row["maximum_marks"]
            )
            if not subject.subject_id or subject.subject_id in self.subjects:
                raise ValueError(f"Invalid or duplicate subject ID: {subject.subject_id}")
            self.subjects[subject.subject_id] = subject

        for row in self.storage.load("marks"):
            student_id = row["student_id"]
            subject_id = row["subject_id"]
            mark = float(row["marks"])
            if student_id not in self.students or subject_id not in self.subjects:
                raise ValueError("Marks CSV refers to an unknown student or subject.")
            if (
                not math.isfinite(mark)
                or not 0 <= mark <= self.subjects[subject_id].maximum_marks
            ):
                raise ValueError("Marks CSV contains a mark outside the allowed range.")
            key = (student_id, subject_id)
            if key in self.marks:
                raise ValueError("Marks CSV contains a duplicate student/subject pair.")
            self.marks[key] = mark

        for row in self.storage.load("attendance"):
            student_id = row["student_id"]
            date = self._validated_date(row["date"])
            status = row["status"].strip().title()
            if student_id not in self.students:
                raise ValueError("Attendance CSV refers to an unknown student.")
            if status not in ("Present", "Absent"):
                raise ValueError("Attendance CSV status must be Present or Absent.")
            key = (student_id, date)
            if key in self.attendance:
                raise ValueError("Attendance CSV contains a duplicate student/date pair.")
            self.attendance[key] = status

    @staticmethod
    def _required_text(value, label):
        value = value.strip()
        if not value:
            raise ValueError(f"{label} cannot be empty.")
        return value

    @staticmethod
    def _validated_date(value):
        try:
            return datetime.strptime(value.strip(), "%Y-%m-%d").strftime("%Y-%m-%d")
        except ValueError as error:
            raise ValueError("Date must use YYYY-MM-DD format.") from error

    def _save_students(self):
        self.storage.save("students", [
            {
                "student_id": item.student_id,
                "name": item.name,
                "course": item.course,
                "year": item.year,
                "contact": item.contact,
            }
            for item in self.students.values()
        ])

    def _save_subjects(self):
        self.storage.save("subjects", [
            {
                "subject_id": item.subject_id,
                "subject_name": item.subject_name,
                "maximum_marks": item.maximum_marks,
            }
            for item in self.subjects.values()
        ])

    def _save_marks(self):
        self.storage.save("marks", [
            {"student_id": student_id, "subject_id": subject_id, "marks": mark}
            for (student_id, subject_id), mark in self.marks.items()
        ])

    def _save_attendance(self):
        self.storage.save("attendance", [
            {"student_id": student_id, "date": date, "status": status}
            for (student_id, date), status in self.attendance.items()
        ])

    def add_student(self, student_id, name, course, year, contact):
        student_id = self._required_text(student_id, "Student ID")
        if student_id in self.students:
            raise ValueError(f"Student ID '{student_id}' already exists.")
        name = self._required_text(name, "Name")
        course = self._required_text(course, "Course")
        contact = self._required_text(contact, "Contact")
        year = int(year)
        if year < 1:
            raise ValueError("Year must be a positive whole number.")
        student = Student(student_id, name, course, year, contact)
        self.students[student_id] = student
        self._save_students()
        return student

    def get_student(self, student_id):
        student_id = student_id.strip()
        if student_id not in self.students:
            raise KeyError(f"No student found with ID '{student_id}'.")
        return self.students[student_id]

    def update_student(self, student_id, name, course, year, contact):
        student = self.get_student(student_id)
        name = self._required_text(name, "Name")
        course = self._required_text(course, "Course")
        contact = self._required_text(contact, "Contact")
        year = int(year)
        if year < 1:
            raise ValueError("Year must be a positive whole number.")
        student.update_profile(name, course, year, contact)
        self._save_students()
        return student

    def delete_student(self, student_id):
        student = self.get_student(student_id)
        del self.students[student.student_id]
        self.marks = {
            key: value for key, value in self.marks.items()
            if key[0] != student.student_id
        }
        self.attendance = {
            key: value for key, value in self.attendance.items()
            if key[0] != student.student_id
        }
        self._save_students()
        self._save_marks()
        self._save_attendance()
        return student

    def add_subject(self, subject_id, subject_name, maximum_marks):
        subject_id = self._required_text(subject_id, "Subject ID")
        if subject_id in self.subjects:
            raise ValueError(f"Subject ID '{subject_id}' already exists.")
        subject_name = self._required_text(subject_name, "Subject name")
        maximum_marks = float(maximum_marks)
        subject = Subject(subject_id, subject_name, maximum_marks)
        self.subjects[subject_id] = subject
        self._save_subjects()
        return subject

    def update_subject(self, subject_id, subject_name, maximum_marks):
        subject_id = subject_id.strip()
        if subject_id not in self.subjects:
            raise KeyError(f"No subject found with ID '{subject_id}'.")
        subject_name = self._required_text(subject_name, "Subject name")
        maximum_marks = float(maximum_marks)
        if not math.isfinite(maximum_marks) or maximum_marks <= 0:
            raise ValueError("Maximum marks must be greater than zero.")
        for (marked_student_id, marked_subject_id), mark in self.marks.items():
            if marked_subject_id == subject_id and mark > maximum_marks:
                raise ValueError(
                    f"Maximum marks cannot be below an existing mark ({mark:g})."
                )
        subject = self.subjects[subject_id]
        subject.subject_name = subject_name
        subject.maximum_marks = maximum_marks
        self._save_subjects()
        return subject

    def delete_subject(self, subject_id):
        subject_id = subject_id.strip()
        if subject_id not in self.subjects:
            raise KeyError(f"No subject found with ID '{subject_id}'.")
        subject = self.subjects.pop(subject_id)
        self.marks = {
            key: value for key, value in self.marks.items()
            if key[1] != subject_id
        }
        self._save_subjects()
        self._save_marks()
        return subject

    def assign_mark(self, student_id, subject_id, mark):
        student = self.get_student(student_id)
        subject_id = subject_id.strip()
        if subject_id not in self.subjects:
            raise KeyError(f"No subject found with ID '{subject_id}'.")
        mark = float(mark)
        maximum = self.subjects[subject_id].maximum_marks
        if not math.isfinite(mark) or not 0 <= mark <= maximum:
            raise ValueError(f"Marks must be between 0 and {maximum:g}.")
        key = (student.student_id, subject_id)
        previous = self.marks.get(key)
        self.marks[key] = mark
        self._save_marks()
        return previous

    def student_result(self, student_id):
        student = self.get_student(student_id)
        student_marks = {
            subject_id: mark
            for (marked_student_id, subject_id), mark in self.marks.items()
            if marked_student_id == student.student_id
        }
        return Result(student.student_id, student_marks, self.subjects)

    def report_card(self, student_id):
        result = self.student_result(student_id)
        missing = sorted(set(self.subjects) - set(result.subject_marks))
        if missing:
            names = ", ".join(self.subjects[item].subject_name for item in missing)
            raise ValueError(f"Report card unavailable; marks are missing for: {names}.")
        if not self.subjects:
            raise ValueError("Add at least one subject before generating report cards.")
        return result

    def class_toppers(self):
        results = []
        for student_id in self.students:
            result = self.student_result(student_id)
            if len(result.subject_marks) == len(self.subjects) and self.subjects:
                results.append((self.students[student_id], result))
        return sorted(results, key=lambda item: item[1].percentage, reverse=True)

    def subject_average(self, subject_id):
        subject_id = subject_id.strip()
        if subject_id not in self.subjects:
            raise KeyError(f"No subject found with ID '{subject_id}'.")
        marks = [
            mark for (student_id, marked_subject_id), mark in self.marks.items()
            if marked_subject_id == subject_id
        ]
        return sum(marks) / len(marks) if marks else None

    def students_below_pass_mark(self, subject_id):
        subject_id = subject_id.strip()
        if subject_id not in self.subjects:
            raise KeyError(f"No subject found with ID '{subject_id}'.")
        subject = self.subjects[subject_id]
        return [
            (self.students[student_id], mark)
            for (student_id, marked_subject_id), mark in self.marks.items()
            if marked_subject_id == subject_id
            and mark < subject.maximum_marks * 0.35
        ]

    def record_attendance(self, student_id, date, status):
        student = self.get_student(student_id)
        date = self._validated_date(date)
        status = status.strip().title()
        if status not in ("Present", "Absent"):
            raise ValueError("Attendance must be Present or Absent.")
        key = (student.student_id, date)
        previous = self.attendance.get(key)
        self.attendance[key] = status
        self._save_attendance()
        return previous

    def attendance_percentage(self, student_id):
        student = self.get_student(student_id)
        records = [
            status for (recorded_student_id, date), status in self.attendance.items()
            if recorded_student_id == student.student_id
        ]
        if not records:
            return None
        return records.count("Present") / len(records) * 100
