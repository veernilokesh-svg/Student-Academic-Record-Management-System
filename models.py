"""Model classes for the Student Academic Record Management System."""


import math


class Student:
    def __init__(self, student_id, name, course, year, contact):
        self.student_id = student_id.strip()
        self.name = name.strip()
        self.course = course.strip()
        self.year = int(year)
        self.contact = contact.strip()

    def update_profile(self, name, course, year, contact):
        self.name = name.strip()
        self.course = course.strip()
        self.year = int(year)
        self.contact = contact.strip()

    def display(self):
        return (
            f"{self.student_id} | {self.name} | {self.course} | "
            f"Year {self.year} | {self.contact}"
        )


class Subject:
    def __init__(self, subject_id, subject_name, maximum_marks):
        maximum_marks = float(maximum_marks)
        if not math.isfinite(maximum_marks) or maximum_marks <= 0:
            raise ValueError("Maximum marks must be greater than zero.")
        self.subject_id = subject_id.strip()
        self.subject_name = subject_name.strip()
        self.maximum_marks = maximum_marks


class Result:
    """Calculates an overall result from marks and the institute's subjects."""

    def __init__(self, student_id, subject_marks, subjects):
        self.student_id = student_id
        self.subject_marks = dict(subject_marks)
        self.subjects = dict(subjects)
        self.total = sum(self.subject_marks.values())
        self.maximum_total = sum(
            self.subjects[subject_id].maximum_marks
            for subject_id in self.subject_marks
        )
        self.percentage = (
            self.total / self.maximum_total * 100 if self.maximum_total else 0.0
        )
        self.grade = self.calculate_grade(self.percentage)

    @staticmethod
    def calculate_grade(percentage):
        """Boundaries: A+ >= 90, A >= 80, B >= 70, C >= 60,
        D >= 50, E >= 35, and F < 35 percent.
        """
        if percentage >= 90:
            return "A+"
        if percentage >= 80:
            return "A"
        if percentage >= 70:
            return "B"
        if percentage >= 60:
            return "C"
        if percentage >= 50:
            return "D"
        if percentage >= 35:
            return "E"
        return "F"

    def subject_status(self, subject_id):
        mark = self.subject_marks[subject_id]
        maximum = self.subjects[subject_id].maximum_marks
        return "PASS" if mark >= maximum * 0.35 else "FAIL"

    def overall_status(self):
        if not self.subject_marks:
            return "NO MARKS"
        if set(self.subject_marks) != set(self.subjects):
            return "INCOMPLETE"
        return (
            "PASS"
            if all(self.subject_status(subject_id) == "PASS"
                   for subject_id in self.subject_marks)
            else "FAIL"
        )
