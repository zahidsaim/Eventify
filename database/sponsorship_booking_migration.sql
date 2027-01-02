-- Run this migration once against the existing Eventify database.
CREATE TABLE IF NOT EXISTS sponsorship_package (
    package_id INT AUTO_INCREMENT PRIMARY KEY,
    event_id INT NOT NULL,
    tier ENUM('Bronze', 'Silver', 'Gold') NOT NULL,
    price DECIMAL(12, 2) NOT NULL DEFAULT 0,
    benefits TEXT NOT NULL,
    slots_available INT NOT NULL DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_package_event FOREIGN KEY (event_id) REFERENCES event(event_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS sponsorship (
    sponsorship_id INT AUTO_INCREMENT PRIMARY KEY,
    package_id INT NOT NULL,
    sponsor_id INT NOT NULL,
    status ENUM('Pending', 'Approved', 'Rejected') NOT NULL DEFAULT 'Pending',
    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    reviewed_at TIMESTAMP NULL,
    CONSTRAINT fk_sponsorship_package FOREIGN KEY (package_id) REFERENCES sponsorship_package(package_id) ON DELETE CASCADE,
    CONSTRAINT fk_sponsorship_sponsor FOREIGN KEY (sponsor_id) REFERENCES sponsor(sponsor_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS notification (
    notification_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    message VARCHAR(255) NOT NULL,
    notification_type VARCHAR(50) NOT NULL DEFAULT 'general',
    is_read BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_notification_user FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS feedback (
    feedback_id INT AUTO_INCREMENT PRIMARY KEY,
    event_id INT NOT NULL,
    participant_id INT NOT NULL,
    rating TINYINT NOT NULL,
    comment TEXT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY unique_event_participant_feedback (event_id, participant_id),
    CONSTRAINT chk_feedback_rating CHECK (rating BETWEEN 1 AND 5),
    CONSTRAINT fk_feedback_event FOREIGN KEY (event_id) REFERENCES event(event_id) ON DELETE CASCADE,
    CONSTRAINT fk_feedback_participant FOREIGN KEY (participant_id) REFERENCES participant(participant_id) ON DELETE CASCADE
);
