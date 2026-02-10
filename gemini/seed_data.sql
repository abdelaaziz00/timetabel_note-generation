-- Disable foreign key checks to avoid errors during truncation
SET FOREIGN_KEY_CHECKS = 0;

-- 1. Clear existing data
TRUNCATE TABLE time_table;
TRUNCATE TABLE student_subject_information;
TRUNCATE TABLE supervision;
TRUNCATE TABLE module;
TRUNCATE TABLE courses;
TRUNCATE TABLE student;
TRUNCATE TABLE subject;
TRUNCATE TABLE classes;
TRUNCATE TABLE teatcher; -- Note: Using user's specific spelling
TRUNCATE TABLE admin;

-- 2. Insert Data into 'admin'
INSERT INTO admin (username, password) VALUES 
('admin', 'admin123');

-- 3. Insert Data into 'teatcher'
-- Assuming columns: id, name, specialty, email
-- Modify column names if they differ in your actual database structure
INSERT INTO teatcher (id, name, specialty, email) VALUES 
(1, 'John Smith', 'Mathematics', 'john@school.com'),
(2, 'Sarah Jones', 'Physics', 'sarah@school.com'),
(3, 'Mike Brown', 'Chemistry', 'mike@school.com'),
(4, 'Emily Davis', 'English', 'emily@school.com');

-- 4. Insert Data into 'classes'
-- Assuming columns: id, name
INSERT INTO classes (id, name) VALUES 
(1, 'Grade 10A'),
(2, 'Grade 10B'),
(3, 'Grade 11A');

-- 5. Insert Data into 'subject'
-- Assuming columns: id, name
INSERT INTO subject (id, name) VALUES 
(1, 'Mathematics'),
(2, 'Physics'),
(3, 'Chemistry'),
(4, 'English'),
(5, 'Computer Science');

-- 6. Insert Data into 'student'
-- Assuming columns: id, name, class_id
INSERT INTO student (id, name, class_id) VALUES 
(1, 'Alice Johnson', 1),
(2, 'Bob Williams', 1),
(3, 'Charlie Brown', 2);

-- 7. Insert Data into 'time_table'
-- Assuming columns: id, class_id, teacher_id, subject_id, day, start_time, end_time
INSERT INTO time_table (class_id, teacher_id, subject_id, day, start_time, end_time) VALUES 
(1, 1, 1, 'Monday', '08:00:00', '09:00:00'), -- Grade 10A, John Smith, Math
(1, 2, 2, 'Monday', '09:00:00', '10:00:00'), -- Grade 10A, Sarah Jones, Physics
(2, 3, 3, 'Monday', '08:00:00', '09:00:00'); -- Grade 10B, Mike Brown, Chemistry

-- Re-enable foreign key checks
SET FOREIGN_KEY_CHECKS = 1;

-- Output success message
SELECT 'Data insert completed successfully' AS status;
