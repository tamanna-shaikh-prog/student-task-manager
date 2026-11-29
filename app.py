from flask import Flask, render_template, request, redirect, session

from db_config import get_database_connection
app = Flask(__name__)

app.secret_key = 'student_task_manager'

#login page
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        # Create database connection
        connection = get_database_connection()
        cursor = connection.cursor(dictionary=True)

        # Fixed SQL query (removed invalid 'ELSE')
        query = "SELECT * FROM users WHERE username = %s AND password = %s"
        cursor.execute(query, (username, password))
        user = cursor.fetchone()

        cursor.close()
        connection.close()

        # Check if user is authenticated
        if user:
            session["user_id"] = user["user_id"]
            session["full_name"] = user["full_name"]
            return redirect("/")
        else:
            return render_template("login.html", error="Invalid Username or Password")

    # Runs when request.method == "GET"
    return render_template("login.html", error=None)

#logout route
@app.route('/logout')
def logout():

    session.clear()

    return redirect('/login')




@app.route('/')
def home():

    #check user login 
    if 'user_id' not in session:

        return redirect('/login')

    
    #creating a database connection
    connection = get_database_connection()

    # create a cursor to execute SQL queries
    cursor = connection.cursor()

    #total studens
    cursor.execute("select count(*) from students")

    # fetch the count of students from the result
    total_students = cursor.fetchone()[0]

    #total task
    cursor.execute("SELECT COUNT(*) FROM tasks")

    # fetch the count of students from the result
    total_tasks = cursor.fetchone()[0]

    # total attendance
    cursor.execute("SELECT COUNT(*) FROM attendance")

    # fetch the count of students from the result
    total_attendance_records = cursor.fetchone()[0]

    # total attendance
    cursor.execute("SELECT COUNT(*) FROM student_tasks")
    
    # fetch the count of students from the result
    total_assignments = cursor.fetchone()[0]

    cursor.close()
    connection.close()


    return render_template(
        "index.html",
        total_students=total_students,
        total_tasks=total_tasks,
        total_attendance_records=total_attendance_records,
        total_assignments=total_assignments
    )


# add student page
@app.route('/add_student/', methods=['GET', 'POST'])
def add_student():

    #check user login 
    if 'user_id' not in session:
    
        return redirect('/login')

    # Create database connection
    connection = get_database_connection()

    # Create cursor object
    cursor = connection.cursor(dictionary=True)

    if request.method == 'POST':

        # Get form data
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        gender = request.form['gender']
        mobile_number = request.form['mobile_number']
        email = request.form['email']
        course_name = request.form['course_name']

        # sql insert query to add student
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
            VALUES
            (%s, %s, %s, %s, %s, %s, CURDATE())
        """

        # execute query
        cursor.execute(
            query,
            (
                first_name,
                last_name,
                gender,
                mobile_number,
                email,
                course_name
            )
        )

        # save changes
        connection.commit()

        # close connection
        cursor.close()
        connection.close()

        # redirect to Students list page
        return redirect('/students')
        # load page
    return render_template (
        'add_student.html'
    )

# Students list page
@app.route('/students')
def students():

    #check user login 
    if 'user_id' not in session:
    
        return redirect('/login')

    #create database connection
    connection = get_database_connection()

    #create cursor object
    cursor = connection.cursor(dictionary=True)

    # SQL query to fetch all students
    query = """
        SELECT * FROM students
        ORDER BY student_id DESC
    """

    #execute query
    cursor.execute(query)

    # fetch all students
    student_list = cursor.fetchall()

    # close connection
    cursor.close()

    connection.close()

    # send data to HTML page
    return render_template(
        'students.html',
        students=student_list
    )


# Edit student page
@app.route('/edit_student/<int:student_id>',methods=['GET','POST'])
def edit_student(student_id):

    #check user login 
    if 'user_id' not in session:
    
        return redirect('/login')

    # Create database connection
    connection = get_database_connection()

    # Create cursor object
    cursor = connection.cursor(dictionary=True)

    # Check forms submission
    if request.method == 'POST':

        # Get form data
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        gender = request.form['gender']
        mobile_number = request.form['mobile_number']
        email = request.form['email']
        course_name = request.form['course_name']

        # SQL update query
        query = """
            UPDATE students
            SET
                first_name = %s,
                last_name = %s,
                gender = %s,
                mobile_number = %s,
                email = %s,
                course_name = %s
            WHERE student_id = %s 
        """

        cursor.execute(
        query,
        (
            first_name,
            last_name,
            gender,
            mobile_number,
            email,
            course_name,
            student_id
        )
    )

        # save changes
        connection.commit()

        # close connection
        cursor.close()

        connection.close()

        # Redirect to student list
        return redirect('/students')

    # Fetch existing student data
    query="""
        SELECT * from students
        WHERE student_id = %s
    """ 

    cursor.execute(query,(student_id,))

    # Fetch single student
    student = cursor.fetchone()

    # close connection
    cursor.close()

    connection.close()

    # Load edit page
    return render_template(
        'edit_student.html',
        student=student
        )

@app.route('/delete_student/<int:student_id>')
def delete_student(student_id):

    #check user login 
    if 'user_id' not in session:
    
        return redirect('/login')

    # Create database connection
    connection = get_database_connection()

    # Create cursor object
    cursor = connection.cursor(dictionary=True)

    # Sql delete query
    query = """
        DELETE FROM students 
        WHERE student_id = %s
    """
    cursor.execute(query,(student_id,))

    # save changes
    connection.commit()

    cursor.close()
    connection.close()

    return redirect('/students')

# Attendence page
@app.route('/attendance',methods=['GET','POST'])
def attendance():

    #check user login 
    if 'user_id' not in session:
    
        return redirect('/login')

    # Create database connection
    connection = get_database_connection()

    # Create cursor object
    cursor = connection.cursor(dictionary=True)

    # save attendance details from the attendance form
    if request.method == 'POST':

        # Get form data
        student_id = request.form['student_id']
        attendance_date = request.form['attendance_date']
        attendance_status = request.form['attendance_status']
        remark = request.form['remark']

        # SQL insert query
        query = """
            INSERT INTO attendance
            (
                student_id,
                attendance_date,
                attendance_status,
                remark
            )
            VALUES
            (%s, %s, %s, %s )
        """

        # Execute query
        cursor.execute(
            query,
            (
                student_id,
                attendance_date,
                attendance_status,
                remark
            )
        )

        # save changes
        connection.commit()

        # redirect to attendance page
        return redirect('/attendance')

        # Fetch all students
    query = """
            SELECT * 
            FROM students 
            ORDER BY first_name ASC
    """
        
    cursor.execute(query)
        
        # Fetch students
    student_list = cursor.fetchall()
        
        # Close connection
    cursor.close()
    connection.close()
        
        # Load page
    return render_template(
        'attendance.html',
        students=student_list
    )

# Attendance report page
@app.route('/attendance_report')
def attendance_report():

    #check user login 
    if 'user_id' not in session:
    
        return redirect('/login')

    # Create database connection
    connection = get_database_connection()

    # create cursor object
    cursor = connection.cursor(dictionary=True)

    # SQL query with inner join
    query = """
        SELECT
        
            attendance.attendance_id,
            attendance.attendance_date,
            attendance.attendance_status,
            attendance.remark,

            students.first_name,
            students.last_name,
            students.course_name

        FROM attendance

        INNER JOIN students
            ON attendance.student_id = students.student_id
            ORDER BY attendance.attendance_id DESC
    """

    cursor.execute(query)


    # fetch attendance records
    attendance_list = cursor.fetchall()

    cursor.close()

    connection.close()

    return render_template(
        'attendance_report.html',
        attendance_records=attendance_list
    )

# Add Task Page

@app.route('/add_task', methods=['GET', 'POST'])
def add_task():

    #check user login 
    if 'user_id' not in session:
    
        return redirect('/login')

    # Save task
    if request.method == 'POST':

        # Get form data
        task_name = request.form['task_name']
        task_description = request.form['task_description']
        due_date = request.form['due_date']
        maximum_marks = request.form['maximum_marks']


        # create database connection
        connection = get_database_connection()

        # create cursor object
        cursor = connection.cursor()

        # SQL insert query
        query = """
            insert into tasks
            (
                task_name,
                task_description,
                due_date,
                maximum_marks
                )
                VALUES
                (%s, %s, %s, %s)
            """

        # execute query
        cursor.execute(
            query,
            (
                task_name,
                task_description,
                due_date,
                maximum_marks
            )
        )

        # save changes
        connection.commit()

        # close connection
        cursor.close()
        connection.close()

        return redirect('/tasks')

    return render_template('add_task.html')


# Task List Page
@app.route('/tasks')
def tasks():

    #check user login 
    if 'user_id' not in session:
    
        return redirect('/login')

    # Create database connection
    connection = get_database_connection()

    # create cursor object
    cursor = connection.cursor(dictionary=True)

    # SQL query to retrieve all tasks
    query = """
        select * from tasks
        order by task_id DESC
    """

    cursor.execute(query)

    # Fetch tasks list
    task_list = cursor.fetchall()

    # close connection
    cursor.close()
    connection.close()

    # Load page
    return render_template(
        'tasks.html',
        tasks=task_list
    )

# Assign Task Page
@app.route('/assign_task', methods=['GET', 'POST'])
def assign_task():

    #check user login 
    if 'user_id' not in session:
    
        return redirect('/login')

    # create database connection
    connection = get_database_connection()

    # cursor object
    cursor = connection.cursor(dictionary=True)

    # Save Assignment
    if request.method == 'POST':

        # Get form data
        student_id = request.form['student_id']
        task_id = request.form['task_id']
        submission_status = request.form['submission_status']
        marks_obtained = request.form['marks_obtained']
        remarks = request.form['remarks']

        # SQL insert query
        query = """
            insert into student_tasks
            (
                student_id,
                task_id,
                submission_status,
                marks_obtained,
                remarks,
                submission_date
            )
            values
            (%s, %s, %s, %s, %s, CURDATE())
        """

        cursor.execute(
            query,
            (
                student_id,
                task_id,
                submission_status,
                marks_obtained,
                remarks
            )
        )

        # save change
        connection.commit()

        # Redirect page to the Student task report page
        return redirect('/student_tasks')

        # Fetch students list
    cursor.execute("""
        SELECT * FROM students
        ORDER BY first_name ASC
    """)

    student_list = cursor.fetchall()

        # Fetch Tasks list
    cursor.execute("""
        select * from tasks
        order by task_name ASC
    """)

    task_list = cursor.fetchall()

        # close connection
    cursor.close()
    connection.close()

        # Load page
    return render_template(
            'assign_task.html',
            students=student_list,
            tasks=task_list
        )

    # Student Task Report page
@app.route('/student_tasks')
def student_tasks():

        #check user login 
        if 'user_id' not in session:
        
            return redirect('/login')

        # create database connection
        connection = get_database_connection()

        # cursor object
        cursor = connection.cursor(dictionary=True)

        # SQL query with multiple joins
        query = """
            select
            
                student_tasks.student_task_id,
                student_tasks.submission_status,
                student_tasks.marks_obtained,
                student_tasks.submission_date,
                student_tasks.remarks,
                
                students.first_name,
                students.last_name,
                
                tasks.task_name,
                tasks.maximum_marks
                
                from student_tasks
                
                inner join students
                    on student_tasks.student_id = students.student_id
                    
                    inner join tasks
                        on student_tasks.task_id = tasks.task_id
                        
                        order by student_tasks.student_task_id DESC
                    """

        cursor.execute(query)

        # Fetch records
        task_records = cursor.fetchall()

        # close connection
        cursor.close()

        connection.close()

        # Load page
        return render_template(
            'student_tasks.html',
            task_records=task_records
        )

#Attendance summary
@app.route('/attendance_summary')
def attendance_summary():

        #check user login 
        if 'user_id' not in session:
        
            return redirect('/login')

        #create a databases connection
        connection = get_database_connection()
        
        # create cursor object
        cursor = connection.cursor(dictionary=True)
        
        # SQL query to fetch attendance summary grouped by date
        query = """ 
            SELECT attendance_date, 
            COUNT(attendance_id) AS total_records, 
            SUM(
            CASE WHEN attendance_status = 'Present' 
            THEN 1 
            ELSE 0 
            END
            ) AS total_present,
            SUM(
              CASE WHEN attendance_status = 'Absent' 
              THEN 1 
              ELSE 0 
            END
            ) AS total_absent,
            SUM(
            CASE WHEN attendance_status = 'Leave' 
            THEN 1 
            ELSE 0 
            END
            ) AS total_leave 
            FROM attendance 
            GROUP BY attendance_date 
            ORDER BY attendance_date 
            DESC 
        """
            
        
        cursor.execute(query)
        
        #fetch record
        attendance_summary_records = cursor.fetchall()
        
        #close connection
        cursor.close()

        connection.close()
        
        #load page
        return render_template("attendance_summary.html", attendance_summary_records=attendance_summary_records)

# performance report page

@app.route('/performance_report')
def performance_report():

    #check user login
    if 'user_id' not in session:
        return redirect('/login')

    # create database connection
    connection = get_database_connection()

    # create cursor object
    cursor = connection.cursor(dictionary=True)

    # SQL query with group by and aggregate functions
    query = """
        SELECT

            students.student_id,
            students.first_name,
            students.last_name,
            students.course_name,

            COUNT(student_tasks.student_task_id) AS total_tasks,

            COALESCE(SUM(student_tasks.marks_obtained), 0) AS total_marks,

            COALESCE(AVG(student_tasks.marks_obtained), 0) AS average_marks,

            SUM(
                CASE
                    WHEN LOWER(TRIM(student_tasks.submission_status))
                    IN ('submitted', 'submission')
                    THEN 1
                    ELSE 0
                END
            ) AS submitted_tasks

        FROM students

        LEFT JOIN student_tasks
            ON students.student_id = student_tasks.student_id

        GROUP BY
            students.student_id,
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

    # load report page
    return render_template(
        'performance_report.html',
        performance_records=performance_records
    )


if __name__ == '__main__':
    app.run(debug=True)