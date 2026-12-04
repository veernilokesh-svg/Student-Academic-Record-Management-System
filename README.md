# Student Academic Record Management System

A beginner-friendly, menu-driven Python console project for maintaining student profiles, subjects, marks, results, and attendance. It follows the supplied assignment and uses only Python standard-library modules.

## Project structure

```text
python-project/
|-- app.py                       # Main menu and console interaction
|-- models.py                    # Student, Subject, and Result classes
|-- institute.py                 # Institute operations and business rules
|-- storage.py                   # CSV loading and saving
|-- test_student_management.py   # Automated tests (unittest)
|-- README.md
`-- data/
    |-- students.csv
    |-- subjects.csv
    |-- marks.csv
    `-- attendance.csv
```

The sample CSV records are fictional. The application loads them at startup and saves successful changes to the matching CSV file. If the `data` directory or one of its files is missing, the application creates empty CSV files with the correct headers.

## Requirements and running the project

- Python 3.8 or newer
- No third-party packages

Open a terminal in the project folder and run:

```text
python app.py
```

On Windows, `py app.py` is another option. The app starts with sample records, displays a numbered menu, and returns to the menu after each action. Choose **16. Exit** to close it. Options 17 and 18 update and delete subjects.

Run the automated tests from the project folder:

```text
python -m unittest -v
```

## Menu features

The application supports student add/list/search/update/delete, subject add/list/update/delete, mark assignment and validation, results, complete report cards, class topper ranking, subject averages, below-pass reports, and attendance recording and percentages.

Student and subject IDs are unique. Marks must be between zero and the subject maximum. A mark of at least 35% of the subject maximum passes that subject. Re-entering marks or attendance for the same student and subject/date updates the previous record. Removing a student also removes that student's marks and attendance; removing a subject also removes its marks.

## Grade and result rules

The overall grade uses the percentage for the recorded marks:

| Percentage | Grade |
|---|---|
| 90% or more | A+ |
| 80% to less than 90% | A |
| 70% to less than 80% | B |
| 60% to less than 70% | C |
| 50% to less than 60% | D |
| 35% to less than 50% | E |
| Less than 35% | F |

Subject pass/fail is determined separately using the 35% rule. Overall status is INCOMPLETE while any currently defined subject mark is missing; after all marks are recorded, it is PASS only if every subject passes. A report card and topper ranking require marks for every currently defined subject.

Attendance percentage is `present records / all recorded dates * 100`. Dates must use `YYYY-MM-DD`, with one attendance record per student/date.

## CSV formats

All files are UTF-8 CSV files with a header row:

- `students.csv`: `student_id,name,course,year,contact`
- `subjects.csv`: `subject_id,subject_name,maximum_marks`
- `marks.csv`: `student_id,subject_id,marks` (one row per student/subject)
- `attendance.csv`: `student_id,date,status` (Present or Absent)

Keep the CSV headers unchanged. Do not use real personal or sensitive information in sample data.

## Test cases and expected results

Run `python -m unittest -v`; all listed tests should pass.

| # | Test | Expected result |
|---|---|---|
| 1 | Register a valid student | Student is added and can be found |
| 2 | Register an already-used student ID | Rejected with a duplicate-ID message |
| 3 | Search for an unknown student | Helpful not-found error |
| 4 | Assign a valid mark | Mark, total, percentage, and grade calculate correctly |
| 5 | Assign a mark above the subject maximum | Rejected; no mark is stored |
| 6 | Generate a report with a subject mark missing | Rejected and missing subject is identified |
| 7 | Check marks of 35 and 34.99 out of 100 | 35 passes; 34.99 fails |
| 8 | Record present and absent attendance | Attendance percentage is calculated correctly |
| 9 | Save marks and attendance, then create a new Institute | Values reload from CSV after restart |
| 10 | Check grade boundary values | Grades match the documented ranges |
| 11 | Calculate a subject average and find below-pass students | Correct average and students are returned |
| 12 | Generate complete reports and rank the class | Complete report and descending topper list |
| 13 | Enter malformed attendance date or status | Invalid value is rejected |
| 14 | Delete a student with saved marks and attendance | Student and dependent rows are removed |
| 15 | Lower a subject maximum below an existing mark | Update is rejected; old maximum remains |

## Screenshot checklist for submission

Capture these screenshots while running the application in a terminal:

- [ ] Welcome screen and complete main menu
- [ ] Add or search a student and its success/result message
- [ ] Add a subject or assign marks, including a validation example
- [ ] A completed individual report card
- [ ] Class toppers or subject-wise average
- [ ] Attendance percentage
- [ ] Restart the app and show that saved data remains available

Save screenshots in a separate submission folder; no screenshot files are required for the program to run.

## Presentation / viva notes

- **Objective:** keep student, subject, marks, academic result, and attendance records in CSV files.
- **OOP:** `Student`, `Subject`, and `Result` represent domain data; `Institute` owns the operations; `FileStorage` separates persistence.
- **Collections:** dictionaries provide fast ID lookup, a tuple identifies a student/subject mark, and sets are used to find missing subjects.
- **Validation:** unique IDs, positive year/maximum marks, mark limits, date format, and attendance status are checked before saving.
- **Persistence:** Python's built-in `csv` module reloads records on launch and writes changes to the relevant CSV.
- **Result rules:** each subject uses a 35% pass threshold; the README lists every grade boundary; incomplete marks block report cards and topper rankings.
- **Inheritance:** not needed for this small domain model; composition keeps responsibilities clear.
- **Demo:** show a student lookup, mark update, report card, attendance percentage, then exit and restart to demonstrate persistence.
