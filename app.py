from flask import Flask, render_template, request, redirect, session, url_for

from db_config import get_database_connection

#create Flask application 
app = Flask(__name__)

app.secret_key = 'student_task_manager'

#login page 
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        # create database connection
        connection = get_database_connection()

        # create cursor object
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT *
            FROM users
            WHERE username = %s AND password = %s
        """
        cursor.execute(query, (username, password))
        user = cursor.fetchone()
        cursor.close()
        connection.close()

        # Check if user is authenticated and redirect to home page
        if user:
            session['users_id'] = user['users_id']
            session['full_name'] = user['full_name']

            # if user present in session redirect to Dashboard
            return redirect(url_for('home'))
        else:
            error_message = "Invalid username or password. Please try again."
            return render_template('login.html', error_message=error_message)

    return render_template('login.html')

#logout route
@app.route('/logout')
def logout():  

    session.clear()  # Clear the session data
    return redirect(url_for('login'))  # Redirect to the login page
    
# --------------------------------------------------
# HOME / DASHBOARD
# --------------------------------------------------
@app.route("/")
def home():

    #check user login
    if 'users_id' not in session:

        return redirect(url_for('login'))
    
    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    # TOTAL STUDENTS
    cursor.execute("SELECT COUNT(*) AS total FROM students")
    total_students = cursor.fetchone()['total']

    # TOTAL TASKS
    cursor.execute("SELECT COUNT(*) AS total FROM tasks")
    total_tasks = cursor.fetchone()['total']

    # TOTAL ATTENDANCE
    cursor.execute("SELECT COUNT(*) AS total FROM attendance")
    total_attendance = cursor.fetchone()['total']

    # TOTAL TASK ASSIGNMENTS
    cursor.execute("SELECT COUNT(*) AS total FROM student_tasks")
    total_assignments = cursor.fetchone()['total']

    # CLOSE DATABASE
    cursor.close()
    connection.close()

    # LOAD DASHBOARD
    return render_template(
        "index.html",
        total_students=total_students,
        total_tasks=total_tasks,
        total_attendance=total_attendance,
        total_assignments=total_assignments
    )

# --------------------------------------------------
# ADD STUDENT
# --------------------------------------------------
@app.route("/add_student/", methods=["GET", "POST"])
def add_student():

    # Check user login
    if 'users_id' not in session:
        return redirect(url_for('login'))
        
    if request.method == "POST":

        connection = get_database_connection()
        cursor = connection.cursor()

        first_name = request.form["first_name"]
        last_name = request.form["last_name"]
        gender = request.form["gender"]
        mobile_number = request.form["mobile_number"]
        email = request.form["email"]
        course_name = request.form["course_name"]

        query = """
            INSERT INTO students
            (
                first_name,
                last_name,
                gender,
                mobile_number,
                email,
                course_name,
                admission_date
            )
            VALUES (%s, %s, %s, %s, %s, %s, CURDATE())
        """

        cursor.execute(query, (
            first_name,
            last_name,
            gender,
            mobile_number,
            email,
            course_name
        ))

        connection.commit()

        cursor.close()
        connection.close()

        return redirect(url_for("student"))

    return render_template("add_student.html")


# --------------------------------------------------
# STUDENT LIST
# --------------------------------------------------
@app.route("/student/")
def student():

    # Check user login
    if 'users_id' not in session:
        return redirect(url_for('login'))

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT *
        FROM students
        ORDER BY student_id DESC
    """

    cursor.execute(query)

    student_list = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "student.html",
        students=student_list
    )


# --------------------------------------------------
# EDIT STUDENT
# --------------------------------------------------
@app.route("/edit_student/<int:student_id>", methods=["GET", "POST"])
def edit_student(student_id):

    # Check user login
    if 'users_id' not in session:
        return redirect(url_for('login'))
        
    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    if request.method == "POST":

        first_name = request.form["first_name"]
        last_name = request.form["last_name"]
        gender = request.form["gender"]
        mobile_number = request.form["mobile_number"]
        email = request.form["email"]
        course_name = request.form["course_name"]

        query = """
            UPDATE students
            SET
                first_name=%s,
                last_name=%s,
                gender=%s,
                mobile_number=%s,
                email=%s,
                course_name=%s
            WHERE student_id=%s
        """

        cursor.execute(query, (
            first_name,
            last_name,
            gender,
            mobile_number,
            email,
            course_name,
            student_id
        ))

        connection.commit()

        cursor.close()
        connection.close()

        return redirect(url_for("student"))

    query = """
        SELECT *
        FROM students
        WHERE student_id=%s
    """

    cursor.execute(query, (student_id,))

    student_data = cursor.fetchone()

    cursor.close()
    connection.close()

    if student_data is None:
        return "Student not found", 404

    return render_template(
        "edit_student.html",
        student=student_data
    )


# --------------------------------------------------
# DELETE STUDENT
# --------------------------------------------------
@app.route("/delete_student/<int:student_id>")
def delete_student(student_id):

    # Check user login
    if 'users_id' not in session:
        return redirect(url_for('login'))

    connection = get_database_connection()
    cursor = connection.cursor()

    query = """
        DELETE FROM attendance
        WHERE student_id = %s
    """

    cursor.execute(query, (student_id,))

    query = """
        DELETE FROM students
        WHERE student_id = %s
    """

    cursor.execute(query, (student_id,))

    connection.commit()

    cursor.close()
    connection.close()

    return redirect(url_for("student"))


# --------------------------------------------------
# ATTENDANCE
# --------------------------------------------------


@app.route('/attendance/', methods=['GET', 'POST'])
def attendance():

    # Check user login
    if 'users_id' not in session:
        return redirect(url_for('login'))

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    if request.method == 'POST':

        student_id = request.form.get('student_id')
        attendance_date = request.form.get('attendance_date')
        attendance_status = request.form.get('attendance_status')

        # Remark is optional
        remark = request.form.get('remark', '').strip()

        query = """
            INSERT INTO attendance
            (
                student_id,
                attendance_date,
                attendance_status,
                remark
            )
            VALUES (%s, %s, %s, %s)
        """

        cursor.execute(query, (
            student_id,
            attendance_date,
            attendance_status,
            remark
        ))

        connection.commit()

        cursor.close()
        connection.close()

        return redirect(url_for('attendance_report'))

    # Fetch students
    cursor.execute("""
        SELECT student_id, first_name, last_name
        FROM students
        ORDER BY first_name
    """)

    student_list = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        'attendance.html',
        student=student_list
    )


# --------------------------------------------------
# ATTENDANCE REPORT
# --------------------------------------------------
@app.route("/attendance_report/")
def attendance_report():

    # Check user login
    if 'users_id' not in session:
        return redirect(url_for('login'))

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            attendance.attendance_id,
            students.first_name,
            students.last_name,
            students.course_name,
            attendance.attendance_date,
            attendance.attendance_status,
            attendance.remark

        FROM attendance

        INNER JOIN students
        ON attendance.student_id = students.student_id

        ORDER BY attendance.attendance_id DESC
    """

    cursor.execute(query)

    attendance_list = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "attendance_report.html",
        attendance_records=attendance_list
    )


# --------------------------------------------------
# ADD TASK
# --------------------------------------------------
@app.route('/add_task/', methods=['GET', 'POST'])
def add_task():

    # Check user login
    if 'users_id' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':

        task_name = request.form['task_name']
        task_description = request.form['task_description']
        due_date = request.form['due_date']
        maximum_marks = request.form['maximum_marks']

        connection = get_database_connection()
        cursor = connection.cursor()

        query = """
            INSERT INTO tasks
            (task_name, task_description, due_date, maximum_marks)
            VALUES (%s, %s, %s, %s)
        """

        cursor.execute(query, (
            task_name,
            task_description,
            due_date,
            maximum_marks
        ))

        connection.commit()
        cursor.close()
        connection.close()

        return redirect(url_for('tasks'))

    return render_template('add_task.html')

# --------------------------------------------------
# TASKS 
# --------------------------------------------------
@app.route('/tasks/')
def tasks():

    # Check user login
    if 'users_id' not in session:
        return redirect(url_for('login'))

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT *
        FROM tasks
        ORDER BY task_id DESC
    """

    cursor.execute(query)
    task_list = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        'tasks.html',
        tasks=task_list
    )


# --------------------------------------------------
# ASSIGN TASK TO STUDENT
# --------------------------------------------------
@app.route('/assign_task', methods=['GET', 'POST'])
def assign_task():

    # Check user login
    if 'users_id' not in session:
        return redirect(url_for('login'))

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    if request.method == 'POST':
        student_id = request.form['student_id']
        task_id = request.form['task_id']
        submission_status = request.form['submission_status']
        marks_obtained = request.form['marks_obtained']
        remark = request.form['remarks']

        query = """
            INSERT INTO student_tasks
            (
                student_id,
                task_id,
                marks_obtained,
                submission_date,
                submission_status,
                remarks
            )
            VALUES (%s, %s, %s, CURDATE(), %s, %s)
        """

        cursor.execute(query, (
            student_id,
            task_id,
            marks_obtained,
            submission_status,
            remark
        ))

        connection.commit()

        cursor.close()
        connection.close()

        return redirect('/student_tasks')

    # Fetch all students
    query = """
        SELECT *
        FROM students
        ORDER BY first_name ASC
    """

    cursor.execute(query)

    student_list = cursor.fetchall()

    # Fetch all tasks
    query = """
        SELECT *
        FROM tasks
        ORDER BY task_name ASC
    """

    cursor.execute(query)

    task_list = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        'assign_task.html',
        students=student_list,
        tasks=task_list
    )


# --------------------------------------------------
# STUDENT TASK REPORT
# --------------------------------------------------
@app.route('/student_tasks', methods=['GET'])
def student_tasks():

    if 'users_id' not in session:
        return redirect(url_for('login'))

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            st.student_task_id,
            st.task_id,
            st.submission_status,
            st.marks_obtained,
            st.submission_date,
            st.remarks,
            s.first_name,
            s.last_name,
            t.task_name,
            t.maximum_marks
        FROM student_tasks AS st
        INNER JOIN students AS s
            ON st.student_id = s.student_id
        INNER JOIN tasks AS t
            ON st.task_id = t.task_id
        ORDER BY st.student_task_id DESC
    """

    cursor.execute(query)
    task_records = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        'student_tasks.html',
        task_records=task_records
    )
#----------------------------------------------
# Attendance summary
#----------------------------------------------

@app.route('/attendance_summary')
def attendance_summary():

    # Check user login
    if 'users_id' not in session:
        return redirect(url_for('login'))

    # Create database connection
    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    # Attendance per date
    query = """
        SELECT
            attendance_date,
            COUNT(attendance_id) AS total_records,
            SUM(
                CASE
                    WHEN LOWER(attendance_status) = 'present' THEN 1
                    ELSE 0
                END
            ) AS total_present,
            SUM(
                CASE
                    WHEN LOWER(attendance_status) = 'absent' THEN 1
                    ELSE 0
                END
            ) AS total_absent,
            SUM(
                CASE
                    WHEN LOWER(attendance_status) = 'leave' THEN 1
                    ELSE 0
                END
            ) AS total_leave
        FROM attendance
        GROUP BY attendance_date
        ORDER BY attendance_date DESC
    """

    # Execute query
    cursor.execute(query)

    # Fetch records
    attendance_summary_records = cursor.fetchall()

    # Close cursor and database connection
    cursor.close()
    connection.close()

    # Render attendance summary template
    return render_template(
        'attendance_summary.html',
        attendance_summary_records=attendance_summary_records
    )


# Performance report page
@app.route('/performance_report')
def performance_report():

    # Check user login
    if 'users_id' not in session:
        return redirect(url_for('login'))

    # Create database connection
    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            students.first_name,
            students.last_name,
            students.course_name,

            COUNT(student_tasks.task_id) AS total_tasks,

            SUM(student_tasks.marks_obtained) AS total_marks,

            AVG(student_tasks.marks_obtained) AS average_marks,

            SUM(CASE
                    WHEN student_tasks.submission_status = 'submitted'
                    THEN 1
                    ELSE 0
                END)
            AS submitted_tasks

        FROM student_tasks

        LEFT JOIN students
        ON students.student_id = student_tasks.student_id

        GROUP BY students.student_id,
        students.first_name,
        students.last_name,
        students.course_name

        ORDER BY total_marks DESC
    """

    cursor.execute(query)

    # Fetch report data
    performance_records = cursor.fetchall()
    cursor.close()
    connection.close()

    return render_template(
        'performance_report.html',
        performance_records=performance_records
    )


# RUN APPLICATION

if __name__ == "__main__":
    app.run(debug=True)