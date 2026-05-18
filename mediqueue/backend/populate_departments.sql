-- Departments
INSERT OR IGNORE INTO departments(name) VALUES('Cardiology');
INSERT OR IGNORE INTO departments(name) VALUES('Orthopedics');
INSERT OR IGNORE INTO departments(name) VALUES('Neurology');
INSERT OR IGNORE INTO departments(name) VALUES('Dermatology');
INSERT OR IGNORE INTO departments(name) VALUES('Pediatrics');

-- Doctors (with correct department_id)
INSERT OR IGNORE INTO doctors(name, department_id, qualification, days, time)
VALUES('Dr. Amit Sharma', 1, 'MD Cardiology', 'Mon, Wed, Fri', '10:00 AM - 12:30 PM,03:00 PM - 06:00 PM');

INSERT OR IGNORE INTO doctors(name, department_id, qualification, days, time)
VALUES('Dr. Sneha Kapoor', 1, 'MBBS, MD', 'Tue, Thu', '09:00 AM - 02:00 PM');

INSERT OR IGNORE INTO doctors(name, department_id, qualification, days, time)
VALUES('Dr. Neha Varma', 2, 'MBBS, MS Ortho', 'Mon, Thu', '09:00 AM - 12:30 PM,02:00 PM - 04:30 PM');

INSERT OR IGNORE INTO doctors(name, department_id, qualification, days, time)
VALUES('Dr. Rohan Mehta', 2, 'MBBS, DNB Ortho', 'Tue, Fri', '10:30 AM - 01:00 PM');

INSERT OR IGNORE INTO doctors(name, department_id, qualification, days, time)
VALUES('Dr. Kavita Joshi', 3, 'MD Neurology', 'Mon, Wed', '11:00 AM - 02:00 PM');

INSERT OR IGNORE INTO doctors(name, department_id, qualification, days, time)
VALUES('Dr. Arjun Singh', 3, 'MBBS, DM Neurology', 'Thu, Fri', '09:00 AM - 12:00 PM');

INSERT OR IGNORE INTO doctors(name, department_id, qualification, days, time)
VALUES('Dr. Priya Nair', 4, 'MD Dermatology', 'Mon, Tue, Thu', '10:00 AM - 01:00 PM,03:00 PM - 05:00 PM');

INSERT OR IGNORE INTO doctors(name, department_id, qualification, days, time)
VALUES('Dr. Suresh Kumar', 5, 'MBBS, MD Pediatrics', 'Mon, Wed, Fri', '09:00 AM - 12:00 PM,02:00 PM - 04:00 PM');

INSERT OR IGNORE INTO doctors(name, department_id, qualification, days, time)
VALUES('Dr. Anjali Reddy', 5, 'MBBS, DCH', 'Tue, Thu', '10:00 AM - 01:00 PM');