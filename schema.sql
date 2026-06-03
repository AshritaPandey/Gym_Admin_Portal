-- Gym & Fitness Membership Portal Database Schema
-- Database: gym_portal

CREATE DATABASE IF NOT EXISTS gym_portal;
USE gym_portal;

-- 1. Create Subscription Plans Table
CREATE TABLE IF NOT EXISTS plans (
    plan_id INT AUTO_INCREMENT PRIMARY KEY,
    plan_name VARCHAR(50) NOT NULL UNIQUE,
    duration_months INT NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    description VARCHAR(255)
);

-- 2. Create Trainers Table
CREATE TABLE IF NOT EXISTS trainers (
    trainer_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100),
    phone VARCHAR(15),
    specialty VARCHAR(100)
);

-- 3. Create Members Table
CREATE TABLE IF NOT EXISTS members (
    member_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE,
    phone VARCHAR(15),
    join_date DATE NOT NULL,
    plan_id INT,
    trainer_id INT,
    status ENUM('Active', 'Inactive') DEFAULT 'Active',
    FOREIGN KEY (plan_id) REFERENCES plans(plan_id) ON DELETE SET NULL,
    FOREIGN KEY (trainer_id) REFERENCES trainers(trainer_id) ON DELETE SET NULL
);

-- 4. Create Attendance Table
CREATE TABLE IF NOT EXISTS attendance (
    attendance_id INT AUTO_INCREMENT PRIMARY KEY,
    member_id INT NOT NULL,
    check_in_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (member_id) REFERENCES members(member_id) ON DELETE CASCADE
);

-- Seed Data for Plans
INSERT IGNORE INTO plans (plan_id, plan_name, duration_months, price, description) VALUES
(1, 'Basic Monthly', 1, 29.99, 'Access to standard gym facilities, cardio and strength zones.'),
(2, 'Quarterly Special', 3, 79.99, 'Standard facility access with 1 complimentary personal training session.'),
(3, 'VIP Annual Pass', 12, 249.99, 'Unlimited access, standard+pool+spa access, 10 personal training sessions, and free juice bar drinks.');

-- Seed Data for Trainers
INSERT IGNORE INTO trainers (trainer_id, name, email, phone, specialty) VALUES
(1, 'Alex Mercer', 'alex.mercer@fitlife.com', '555-0192', 'Strength & Powerlifting'),
(2, 'Sarah Jenkins', 'sarah.j@fitlife.com', '555-0143', 'HIIT & Cardiovascular Conditioning'),
(3, 'David Chen', 'david.chen@fitlife.com', '555-0187', 'Yoga, Mobility & Rehabilitation');

-- Seed Data for Members
INSERT IGNORE INTO members (member_id, name, email, phone, join_date, plan_id, trainer_id, status) VALUES
(1, 'John Doe', 'john.doe@email.com', '555-1101', '2026-01-15', 3, 1, 'Active'),
(2, 'Jane Smith', 'jane.smith@email.com', '555-1102', '2026-03-10', 1, 2, 'Active'),
(3, 'Mike Johnson', 'mike.j@email.com', '555-1103', '2026-04-01', 2, NULL, 'Active'),
(4, 'Emily Watson', 'emily.w@email.com', '555-1104', '2025-05-20', 1, 3, 'Inactive');

-- Seed Data for Attendance (Simulation of last 7 days check-ins)
-- Note: Using NOW() and DATE_SUB to make seed data dynamic and relevant to the current date.
INSERT IGNORE INTO attendance (member_id, check_in_time) VALUES
(1, DATE_SUB(NOW(), INTERVAL 5 HOUR)),
(2, DATE_SUB(NOW(), INTERVAL 4 HOUR)),
(3, DATE_SUB(NOW(), INTERVAL 2 HOUR)),
(1, DATE_SUB(NOW(), INTERVAL 1 DAY)),
(3, DATE_SUB(NOW(), INTERVAL 1 DAY)),
(2, DATE_SUB(NOW(), INTERVAL 2 DAY)),
(1, DATE_SUB(NOW(), INTERVAL 3 DAY)),
(3, DATE_SUB(NOW(), INTERVAL 3 DAY)),
(4, DATE_SUB(NOW(), INTERVAL 4 DAY));
