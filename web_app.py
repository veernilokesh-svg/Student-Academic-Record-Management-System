"""Flask front end for the Student Academic Record Management System."""

from pathlib import Path

from flask import Flask, flash, redirect, render_template, request, url_for

from institute import Institute
from storage import FileStorage


app = Flask(__name__)
app.secret_key = "student-academic-records-local-development"

data_directory = Path(__file__).resolve().parent / "data"
institute = Institute(FileStorage(data_directory))


def flash_error(error):
    flash(str(error), "error")


@app.route("/")
def dashboard():
    toppers = institute.class_toppers()
    present_count = sum(
        1 for status in institute.attendance.values() if status == "Present"
    )
    attendance_total = len(institute.attendance)
    return render_template(
        "dashboard.html",
        student_count=len(institute.students),
        subject_count=len(institute.subjects),
        mark_count=len(institute.marks),
        attendance_percentage=(
            present_count / attendance_total * 100 if attendance_total else None
        ),
        toppers=toppers,
        recent_students=list(institute.students.values())[-5:],
        subjects=[
            {
                "id": subject_id,
                "name": subject.subject_name,
                "average": institute.subject_average(subject_id),
            }
            for subject_id, subject in institute.subjects.items()
        ],
    )


@app.route("/students", methods=["GET", "POST"])
def students():
    if request.method == "POST":
        action = request.form.get("action", "add")
        student_id = request.form.get("student_id", "").strip()
        try:
            if action == "delete":
                institute.delete_student(student_id)
                flash("Student deleted successfully.", "success")
            elif action == "update":
                institute.update_student(
                    student_id,
                    request.form.get("name", ""),
                    request.form.get("course", ""),
                    request.form.get("year", ""),
                    request.form.get("contact", ""),
                )
                flash("Student updated successfully.", "success")
            else:
                institute.add_student(
                    student_id,
                    request.form.get("name", ""),
                    request.form.get("course", ""),
                    request.form.get("year", ""),
                    request.form.get("contact", ""),
                )
                flash("Student added successfully.", "success")
        except (ValueError, KeyError, OSError) as error:
            flash_error(error)
        return redirect(url_for("students"))

    search = request.args.get("q", "").strip().lower()
    records = [
        student for student in institute.students.values()
        if search in " ".join((
            student.student_id,
            student.name,
            student.course,
            student.contact,
        )).lower()
    ]
    return render_template("students.html", students=records, search=search)


@app.route("/subjects", methods=["GET", "POST"])
def subjects():
    if request.method == "POST":
        action = request.form.get("action", "add")
        subject_id = request.form.get("subject_id", "").strip()
        try:
            if action == "delete":
                institute.delete_subject(subject_id)
                flash("Subject deleted successfully.", "success")
            elif action == "update":
                institute.update_subject(
                    subject_id,
                    request.form.get("subject_name", ""),
                    request.form.get("maximum_marks", ""),
                )
                flash("Subject updated successfully.", "success")
            else:
                institute.add_subject(
                    subject_id,
                    request.form.get("subject_name", ""),
                    request.form.get("maximum_marks", ""),
                )
                flash("Subject added successfully.", "success")
        except (ValueError, KeyError, OSError) as error:
            flash_error(error)
        return redirect(url_for("subjects"))

    records = [
        {
            "subject": subject,
            "average": institute.subject_average(subject_id),
            "below": institute.students_below_pass_mark(subject_id),
        }
        for subject_id, subject in institute.subjects.items()
    ]
    return render_template("subjects.html", subjects=records)


@app.route("/marks", methods=["GET", "POST"])
def marks():
    if request.method == "POST":
        try:
            institute.assign_mark(
                request.form.get("student_id", ""),
                request.form.get("subject_id", ""),
                request.form.get("marks", ""),
            )
            flash("Marks saved successfully.", "success")
        except (ValueError, KeyError, OSError) as error:
            flash_error(error)
        return redirect(url_for("marks"))

    rows = []
    for student_id, student in institute.students.items():
        result = institute.student_result(student_id)
        rows.append({"student": student, "result": result})
    return render_template(
        "marks.html",
        rows=rows,
        students=institute.students,
        subjects=institute.subjects,
    )


@app.route("/attendance", methods=["GET", "POST"])
def attendance():
    if request.method == "POST":
        try:
            institute.record_attendance(
                request.form.get("student_id", ""),
                request.form.get("date", ""),
                request.form.get("status", ""),
            )
            flash("Attendance saved successfully.", "success")
        except (ValueError, KeyError, OSError) as error:
            flash_error(error)
        return redirect(url_for("attendance"))

    records = []
    for student_id, student in institute.students.items():
        student_records = [
            (date, status)
            for (recorded_id, date), status in institute.attendance.items()
            if recorded_id == student_id
        ]
        records.append({
            "student": student,
            "percentage": institute.attendance_percentage(student_id),
            "attendance": sorted(student_records, reverse=True),
        })
    return render_template(
        "attendance.html",
        records=records,
        students=institute.students,
    )


@app.route("/report/<student_id>")
def report(student_id):
    try:
        student = institute.get_student(student_id)
        result = institute.report_card(student_id)
    except (ValueError, KeyError) as error:
        flash_error(error)
        return redirect(url_for("marks"))
    return render_template(
        "report.html",
        student=student,
        result=result,
        subjects=institute.subjects,
    )


@app.route("/results", methods=["GET"])
def results():
    selected_id = request.args.get("student_id", "").strip()
    result = None
    student = None
    if selected_id:
        try:
            student = institute.get_student(selected_id)
            result = institute.student_result(selected_id)
        except (ValueError, KeyError) as error:
            flash_error(error)
    return render_template(
        "results.html",
        students=institute.students,
        selected_id=selected_id,
        student=student,
        result=result,
        subjects=institute.subjects,
    )


@app.route("/report-card")
@app.route("/report-card/<student_id>")
def report_card(student_id=None):
    selected_id = student_id or request.args.get("student_id", "").strip()
    if not selected_id:
        return render_template(
            "report_card.html",
            students=institute.students,
            student=None,
            result=None,
            subjects=institute.subjects,
        )
    try:
        student = institute.get_student(selected_id)
        result = institute.report_card(selected_id)
    except (ValueError, KeyError) as error:
        flash_error(error)
        return redirect(url_for("report_card"))
    return render_template(
        "report_card.html",
        students=institute.students,
        student=student,
        result=result,
        subjects=institute.subjects,
    )


@app.route("/toppers")
def toppers():
    return render_template("toppers.html", toppers=institute.class_toppers())


@app.route("/analytics")
def analytics():
    records = []
    for subject_id, subject in institute.subjects.items():
        records.append({
            "id": subject_id,
            "name": subject.subject_name,
            "maximum": subject.maximum_marks,
            "average": institute.subject_average(subject_id),
            "below": institute.students_below_pass_mark(subject_id),
        })
    return render_template("analytics.html", records=records)


@app.errorhandler(500)
def server_error(error):
    flash("An unexpected server error occurred.", "error")
    return redirect(url_for("dashboard"))


if __name__ == "__main__":
    app.run(debug=True)
