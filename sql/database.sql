create database student_task_manager;

use student_task_manager;

create table students
(
student_id int primary key auto_increment,
first_name varchar(100),
last_name varchar(100),
gender varchar(20),
mobile_number varchar(50),
email varchar(50),
course_name varchar(100),
admission_date date
);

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
(
    'Rahul',
    'Patil',
    'Male',
    '9877775645',
    'rahul@test.com',
    'Python',
    CURDATE()
);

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
(
    'Ayush',
    'Chougale',
    'Male',
    '9877775645',
    'ayu@test.com',
    'Python',
    CURDATE()
);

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
(
    'Rahul',
    'Patil',
    'Male',
    '9877775645',
    'rahul@test.com',
    'Python',
    CURDATE()
);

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
(
    'Ayush',
    'Chougale',
    'Male',
    '9877775645',
    'ayu@test.com',
    'Python',
    CURDATE()
);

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
(
    'Vaishnavi',
    'Chougale',
    'Female',
    '12651525522',
    'vaish@test.com',
    'Python',
    CURDATE()
);


select * from students;

CREATE TABLE attemdance
(
	attendance_id INT PRIMARY KEY AUTO_INCREMENT,
    student_id INT,
    attendance_date DATE,
    attendance_status VARCHAR(20),
    remark TEXT,
    FOREIGN KEY (student_id)
    REFERENCES students(student_id)
);

show tables;
USE student_task_manager;
DESCRIBE students;
show databases;
SELECT student_id, first_name, last_name
FROM students;
INSERT INTO attendance
(student_id, attendance_date, attendance_status, remark)
VALUES
(1, CURDATE(), 'Present', 'On Time'),
(2, CURDATE(), 'Absent', 'Did not inform');
SELECT
    a.attendance_id,
    a.student_id,
    s.first_name,
    s.last_name,
    s.course_name,
    a.attendance_date,
    a.attendance_status,
    a.remark
FROM attendance a
JOIN students s
ON a.student_id = s.student_id
ORDER BY a.attendance_date DESC;

create table tasks
	(
	task_id int auto_increment primary key,
    task_name varchar(100) not null,
    due_date date,
    maximum_marks int not null default 100,
    task_description text
    
);

show tables;

describe tasks;
CREATE TABLE student_tasks
(
    student_task_id INT PRIMARY KEY AUTO_INCREMENT,
    student_id INT,
    task_id INT,
    marks_obtained INT,
    submission_date DATE,
    submission_status VARCHAR(50),
    remarks TEXT,
    FOREIGN KEY (student_id)
    REFERENCES students(student_id),
    FOREIGN KEY (task_id)
    REFERENCES tasks(task_id)
);

describe student_tasks;

CREATE TABLE users
(
    users_id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(100),
    password VARCHAR(100),
    full_name VARCHAR(200)
);

INSERT INTO users
(
    username,
    password,
    full_name
)
VALUES
('Aditya', 'Aditya@09', 'Aditya Kenavade');

show tables;