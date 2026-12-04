"""Menu-driven console application."""

from pathlib import Path

from institute import Institute
from storage import FileStorage


MENU = """
1.  Add Student
2.  View Students
3.  Search Student
4.  Update Student
5.  Delete Student
6.  Add Subject
7.  View Subjects
8.  Assign Marks
9.  View Student Results
10. Generate Report Card
11. Display Class Toppers
12. Subject-wise Average
13. Students Below Pass Mark
14. Record Attendance
15. View Attendance Percentage
16. Exit
17. Update Subject
18. Delete Subject
"""


def ask_student_details():
    return (
        input("Student ID: ").strip(),
        input("Name: ").strip(),
        input("Course: ").strip(),
        input("Year: ").strip(),
        input("Contact: ").strip(),
    )


def show_report(institute, student_id):
    student = institute.get_student(student_id)
    result = institute.report_card(student_id)
    print(f"\nREPORT CARD - {student.name} ({student.student_id})")
    print("-" * 58)
    for subject_id, subject in institute.subjects.items():
        mark = result.subject_marks[subject_id]
        status = result.subject_status(subject_id)
        print(
            f"{subject.subject_name:<24} {mark:g}/{subject.maximum_marks:g}"
            f"  {status}"
        )
    print("-" * 58)
    print(
        f"Total: {result.total:g}/{result.maximum_total:g} | "
        f"Percentage: {result.percentage:.2f}% | Grade: {result.grade} | "
        f"Overall: {result.overall_status()}"
    )


def handle_choice(institute, choice):
    if choice == "1":
        student = institute.add_student(*ask_student_details())
        print(f"Student {student.student_id} added successfully.")
    elif choice == "2":
        if not institute.students:
            print("No student records found.")
        else:
            for student in institute.students.values():
                print(student.display())
    elif choice == "3":
        print(institute.get_student(input("Student ID: ")).display())
    elif choice == "4":
        student_id = input("Student ID to update: ").strip()
        name = input("New name: ").strip()
        course = input("New course: ").strip()
        year = input("New year: ").strip()
        contact = input("New contact: ").strip()
        updated = institute.update_student(student_id, name, course, year, contact)
        print(f"Student {updated.student_id} updated successfully.")
    elif choice == "5":
        student_id = input("Student ID to delete: ").strip()
        deleted = institute.delete_student(student_id)
        print(f"Student {deleted.student_id} and related records deleted.")
    elif choice == "6":
        subject_id = input("Subject ID: ").strip()
        subject_name = input("Subject name: ").strip()
        maximum = input("Maximum marks: ").strip()
        institute.add_subject(subject_id, subject_name, maximum)
        print(f"Subject {subject_id} added successfully.")
    elif choice == "7":
        if not institute.subjects:
            print("No subject records found.")
        else:
            for subject in institute.subjects.values():
                print(
                    f"{subject.subject_id} | {subject.subject_name} | "
                    f"Maximum: {subject.maximum_marks:g}"
                )
    elif choice == "8":
        student_id = input("Student ID: ").strip()
        subject_id = input("Subject ID: ").strip()
        mark = input("Marks: ").strip()
        previous = institute.assign_mark(student_id, subject_id, mark)
        message = "Marks assigned" if previous is None else "Marks updated"
        print(f"{message} successfully.")
    elif choice == "9":
        student_id = input("Student ID: ").strip()
        student = institute.get_student(student_id)
        result = institute.student_result(student_id)
        print(f"Results for {student.name} ({student.student_id}):")
        if not result.subject_marks:
            print("No marks have been assigned.")
        for subject_id, mark in result.subject_marks.items():
            subject = institute.subjects[subject_id]
            print(
                f"{subject.subject_name}: {mark:g}/{subject.maximum_marks:g} "
                f"- {result.subject_status(subject_id)}"
            )
        if result.subject_marks:
            print(
                f"Recorded total: {result.total:g}/{result.maximum_total:g}; "
                f"percentage: {result.percentage:.2f}%; grade: {result.grade}; "
                f"status: {result.overall_status()}"
            )
            missing = set(institute.subjects) - set(result.subject_marks)
            if missing:
                print("Overall result is provisional; some subject marks are missing.")
    elif choice == "10":
        show_report(institute, input("Student ID: ").strip())
    elif choice == "11":
        toppers = institute.class_toppers()
        if not toppers:
            print("No complete results are available for ranking.")
        else:
            for rank, (student, result) in enumerate(toppers, start=1):
                print(
                    f"{rank}. {student.name} ({student.student_id}) - "
                    f"{result.percentage:.2f}% ({result.grade})"
                )
    elif choice == "12":
        subject_id = input("Subject ID: ").strip()
        average = institute.subject_average(subject_id)
        if average is None:
            print("No marks have been assigned for this subject.")
        else:
            print(f"Subject average: {average:.2f}")
    elif choice == "13":
        subject_id = input("Subject ID: ").strip()
        below = institute.students_below_pass_mark(subject_id)
        if not below:
            print("No students are below the pass mark for this subject.")
        for student, mark in below:
            print(f"{student.name} ({student.student_id}): {mark:g}")
    elif choice == "14":
        student_id = input("Student ID: ").strip()
        date = input("Date (YYYY-MM-DD): ").strip()
        status = input("Status (Present/Absent): ").strip()
        previous = institute.record_attendance(student_id, date, status)
        message = "Attendance recorded" if previous is None else "Attendance updated"
        print(f"{message} successfully.")
    elif choice == "15":
        student_id = input("Student ID: ").strip()
        percentage = institute.attendance_percentage(student_id)
        if percentage is None:
            print("No attendance has been recorded for this student.")
        else:
            print(f"Attendance percentage: {percentage:.2f}%")
    elif choice == "17":
        subject_id = input("Subject ID to update: ").strip()
        name = input("New subject name: ").strip()
        maximum = input("New maximum marks: ").strip()
        institute.update_subject(subject_id, name, maximum)
        print(f"Subject {subject_id} updated successfully.")
    elif choice == "18":
        subject_id = input("Subject ID to delete: ").strip()
        subject = institute.delete_subject(subject_id)
        print(f"Subject {subject.subject_id} and related marks deleted.")
    elif choice == "16":
        return False
    else:
        print("Please select a number from the menu.")
    return True


def main():
    data_directory = Path(__file__).resolve().parent / "data"
    try:
        institute = Institute(FileStorage(data_directory))
    except (OSError, ValueError) as error:
        print(f"Could not start the application: {error}")
        return

    print("Welcome to the Student Academic Record Management System!")
    while True:
        print(MENU)
        try:
            choice = input("Enter your choice: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting the application.")
            break
        try:
            if not handle_choice(institute, choice):
                print("Thank you for using the system. Goodbye!")
                break
        except (ValueError, KeyError, OSError) as error:
            print(f"Error: {error}")
        print()


if __name__ == "__main__":
    main()
