"""Focused tests for student records, marks, reports, and CSV persistence."""

import tempfile
import unittest
from pathlib import Path

from institute import Institute
from storage import FileStorage


class InstituteTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.data_directory = Path(self.temporary_directory.name)
        self.institute = Institute(FileStorage(self.data_directory))
        self.institute.add_student("S001", "Anu Rao", "Python", 1, "9000000001")
        self.institute.add_student("S002", "Ravi Kumar", "Python", 1, "9000000002")
        self.institute.add_subject("PY", "Python", 100)
        self.institute.add_subject("DB", "Databases", 100)

    def tearDown(self):
        self.temporary_directory.cleanup()

    def test_valid_student_registration(self):
        student = self.institute.get_student("S001")
        self.assertEqual(student.name, "Anu Rao")

    def test_duplicate_student_id_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "already exists"):
            self.institute.add_student("S001", "Other", "Python", 1, "9000000003")

    def test_unknown_student_search_is_helpful(self):
        with self.assertRaisesRegex(KeyError, "No student found"):
            self.institute.get_student("UNKNOWN")

    def test_valid_marks_and_calculation(self):
        self.institute.assign_mark("S001", "PY", 80)
        result = self.institute.student_result("S001")
        self.assertEqual(result.total, 80)
        self.assertEqual(result.percentage, 80)
        self.assertEqual(result.grade, "A")

    def test_marks_above_maximum_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "between 0 and 100"):
            self.institute.assign_mark("S001", "PY", 101)
        self.assertNotIn(("S001", "PY"), self.institute.marks)

    def test_missing_subject_marks_block_report_card(self):
        self.institute.assign_mark("S001", "PY", 80)
        with self.assertRaisesRegex(ValueError, "marks are missing"):
            self.institute.report_card("S001")
        self.assertEqual(self.institute.student_result("S001").overall_status(),
                         "INCOMPLETE")

    def test_pass_fail_boundary_is_35_percent(self):
        self.institute.assign_mark("S001", "PY", 35)
        self.institute.assign_mark("S001", "DB", 34.99)
        result = self.institute.student_result("S001")
        self.assertEqual(result.subject_status("PY"), "PASS")
        self.assertEqual(result.subject_status("DB"), "FAIL")
        self.assertEqual(result.overall_status(), "FAIL")

    def test_attendance_percentage_and_update(self):
        self.institute.record_attendance("S001", "2026-12-01", "Present")
        self.institute.record_attendance("S001", "2026-12-02", "Absent")
        self.institute.record_attendance("S001", "2026-12-02", "Present")
        self.assertEqual(self.institute.attendance_percentage("S001"), 100)

    def test_csv_data_survives_reload(self):
        self.institute.assign_mark("S001", "PY", 88)
        self.institute.record_attendance("S001", "2026-12-03", "Present")
        restarted = Institute(FileStorage(self.data_directory))
        self.assertEqual(restarted.marks[("S001", "PY")], 88)
        self.assertEqual(restarted.attendance[("S001", "2026-12-03")], "Present")

    def test_grade_boundaries(self):
        from models import Result

        self.assertEqual(Result.calculate_grade(90), "A+")
        self.assertEqual(Result.calculate_grade(80), "A")
        self.assertEqual(Result.calculate_grade(70), "B")
        self.assertEqual(Result.calculate_grade(60), "C")
        self.assertEqual(Result.calculate_grade(50), "D")
        self.assertEqual(Result.calculate_grade(35), "E")
        self.assertEqual(Result.calculate_grade(34.99), "F")

    def test_subject_average_and_students_below_pass(self):
        self.institute.assign_mark("S001", "PY", 80)
        self.institute.assign_mark("S002", "PY", 30)
        self.assertEqual(self.institute.subject_average("PY"), 55)
        below = self.institute.students_below_pass_mark("PY")
        self.assertEqual([(student.student_id, mark) for student, mark in below],
                         [("S002", 30)])

    def test_complete_report_card_and_toppers(self):
        for subject_id, mark in (("PY", 90), ("DB", 80)):
            self.institute.assign_mark("S001", subject_id, mark)
        for subject_id, mark in (("PY", 70), ("DB", 60)):
            self.institute.assign_mark("S002", subject_id, mark)
        report = self.institute.report_card("S001")
        self.assertEqual(report.total, 170)
        self.assertEqual(self.institute.class_toppers()[0][0].student_id, "S001")

    def test_invalid_attendance_date_and_status_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "YYYY-MM-DD"):
            self.institute.record_attendance("S001", "12/01/2026", "Present")
        with self.assertRaisesRegex(ValueError, "Present or Absent"):
            self.institute.record_attendance("S001", "2026-12-01", "Late")

    def test_deleting_student_removes_related_records(self):
        self.institute.assign_mark("S001", "PY", 80)
        self.institute.record_attendance("S001", "2026-12-01", "Present")
        self.institute.delete_student("S001")
        restarted = Institute(FileStorage(self.data_directory))
        self.assertNotIn("S001", restarted.students)
        self.assertFalse(any(key[0] == "S001" for key in restarted.marks))
        self.assertFalse(any(key[0] == "S001" for key in restarted.attendance))

    def test_subject_maximum_cannot_invalidate_existing_marks(self):
        self.institute.assign_mark("S001", "PY", 80)
        with self.assertRaisesRegex(ValueError, "below an existing mark"):
            self.institute.update_subject("PY", "Python", 70)
        self.assertEqual(self.institute.subjects["PY"].maximum_marks, 100)


if __name__ == "__main__":
    unittest.main(verbosity=2)
