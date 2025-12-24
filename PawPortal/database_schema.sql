-- PawPortal Database Schema
-- ============================================
-- CORE USER MANAGEMENT
-- ============================================

CREATE TABLE users (
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(100) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    phone_number VARCHAR(20),
    profile_picture_url VARCHAR(500),
    role ENUM('veterinarian', 'animal_handler', 'event_coordinator', 'facility_manager', 'admin') NOT NULL,
    department VARCHAR(100),
    is_active BOOLEAN DEFAULT TRUE,
    last_login TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    unique_identification_key VARCHAR(100) UNIQUE NOT NULL,
    INDEX idx_role (role),
    INDEX idx_email (email),
    INDEX idx_username (username)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE password_reset_tokens (
    token_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    token VARCHAR(255) UNIQUE NOT NULL,
    expires_at TIMESTAMP NOT NULL,
    used BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    INDEX idx_token (token),
    INDEX idx_expires (expires_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE user_sessions (
    session_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    session_token VARCHAR(255) UNIQUE NOT NULL,
    ip_address VARCHAR(45),
    user_agent TEXT,
    expires_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    INDEX idx_token (session_token),
    INDEX idx_user (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- ANIMAL MANAGEMENT
-- ============================================

CREATE TABLE species (
    species_id INT PRIMARY KEY AUTO_INCREMENT,
    common_name VARCHAR(100) NOT NULL,
    scientific_name VARCHAR(150) NOT NULL,
    family VARCHAR(100),
    conservation_status ENUM('extinct', 'extinct_in_wild', 'critically_endangered', 'endangered', 'vulnerable', 'near_threatened', 'least_concern', 'data_deficient') DEFAULT 'data_deficient',
    average_lifespan_years INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_common_name (common_name),
    INDEX idx_scientific_name (scientific_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE dietary_requirements (
    dietary_req_id INT PRIMARY KEY AUTO_INCREMENT,
    species_id INT NOT NULL,
    food_type VARCHAR(100) NOT NULL,
    portion_size DECIMAL(10,2),
    portion_unit VARCHAR(50),
    frequency_per_day INT DEFAULT 1,
    special_instructions TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (species_id) REFERENCES species(species_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE enclosures (
    enclosure_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(150) NOT NULL,
    description TEXT,
    location VARCHAR(200),
    enclosure_type ENUM('indoor', 'outdoor', 'mixed', 'aquatic', 'aviary') NOT NULL,
    capacity INT NOT NULL,
    dimensions_length DECIMAL(10,2),
    dimensions_width DECIMAL(10,2),
    dimensions_height DECIMAL(10,2),
    dimension_unit VARCHAR(20) DEFAULT 'meters',
    status ENUM('active', 'under_maintenance', 'quarantine', 'inactive') DEFAULT 'active',
    temperature_min DECIMAL(5,2),
    temperature_max DECIMAL(5,2),
    humidity_min DECIMAL(5,2),
    humidity_max DECIMAL(5,2),
    light_level_requirements VARCHAR(100),
    water_quality_requirements TEXT,
    last_cleaning_date TIMESTAMP NULL,
    cleaning_frequency_days INT DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_status (status),
    INDEX idx_type (enclosure_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE animals (
    animal_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    species_id INT NOT NULL,
    enclosure_id INT,
    rfid_tag VARCHAR(100) UNIQUE,
    gender ENUM('male', 'female', 'unknown') DEFAULT 'unknown',
    date_of_birth DATE,
    estimated_age_years INT,
    acquisition_date DATE NOT NULL,
    acquisition_source VARCHAR(200),
    current_weight DECIMAL(10,2),
    weight_unit VARCHAR(20) DEFAULT 'kg',
    profile_picture_url VARCHAR(500),
    behavioral_notes TEXT,
    special_care_instructions TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (species_id) REFERENCES species(species_id),
    FOREIGN KEY (enclosure_id) REFERENCES enclosures(enclosure_id) ON DELETE SET NULL,
    INDEX idx_name (name),
    INDEX idx_rfid (rfid_tag),
    INDEX idx_species (species_id),
    INDEX idx_enclosure (enclosure_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE animal_handlers_assignments (
    assignment_id INT PRIMARY KEY AUTO_INCREMENT,
    animal_id INT NOT NULL,
    handler_id INT NOT NULL,
    assigned_date DATE NOT NULL,
    is_primary BOOLEAN DEFAULT FALSE,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (animal_id) REFERENCES animals(animal_id) ON DELETE CASCADE,
    FOREIGN KEY (handler_id) REFERENCES users(user_id) ON DELETE CASCADE,
    INDEX idx_animal (animal_id),
    INDEX idx_handler (handler_id),
    UNIQUE KEY unique_primary_handler (animal_id, is_primary)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- FEEDING MANAGEMENT
-- ============================================

CREATE TABLE feeding_schedules (
    feeding_schedule_id INT PRIMARY KEY AUTO_INCREMENT,
    animal_id INT NOT NULL,
    food_type VARCHAR(100) NOT NULL,
    quantity DECIMAL(10,2) NOT NULL,
    quantity_unit VARCHAR(50) NOT NULL,
    frequency ENUM('daily', 'twice_daily', 'three_times_daily', 'weekly', 'bi_weekly', 'custom') NOT NULL,
    time_of_day TIME,
    custom_frequency_description VARCHAR(200),
    special_instructions TEXT,
    assigned_handler_id INT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (animal_id) REFERENCES animals(animal_id) ON DELETE CASCADE,
    FOREIGN KEY (assigned_handler_id) REFERENCES users(user_id) ON DELETE SET NULL,
    INDEX idx_animal (animal_id),
    INDEX idx_handler (assigned_handler_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE feeding_logs (
    feeding_log_id INT PRIMARY KEY AUTO_INCREMENT,
    feeding_schedule_id INT NOT NULL,
    animal_id INT NOT NULL,
    fed_by_user_id INT NOT NULL,
    feeding_date DATE NOT NULL,
    feeding_time TIME NOT NULL,
    quantity_given DECIMAL(10,2) NOT NULL,
    quantity_unit VARCHAR(50) NOT NULL,
    food_consumed_percentage INT,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (feeding_schedule_id) REFERENCES feeding_schedules(feeding_schedule_id) ON DELETE CASCADE,
    FOREIGN KEY (animal_id) REFERENCES animals(animal_id) ON DELETE CASCADE,
    FOREIGN KEY (fed_by_user_id) REFERENCES users(user_id),
    INDEX idx_animal (animal_id),
    INDEX idx_date (feeding_date),
    INDEX idx_handler (fed_by_user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE food_inventory (
    inventory_id INT PRIMARY KEY AUTO_INCREMENT,
    food_name VARCHAR(100) NOT NULL,
    food_type VARCHAR(100),
    quantity_available DECIMAL(10,2) NOT NULL,
    quantity_unit VARCHAR(50) NOT NULL,
    reorder_threshold DECIMAL(10,2),
    supplier VARCHAR(200),
    cost_per_unit DECIMAL(10,2),
    expiration_date DATE,
    storage_location VARCHAR(100),
    last_restocked_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_food_name (food_name),
    INDEX idx_expiration (expiration_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- MEDICAL MANAGEMENT
-- ============================================

CREATE TABLE medical_records (
    medical_record_id INT PRIMARY KEY AUTO_INCREMENT,
    animal_id INT NOT NULL,
    veterinarian_id INT NOT NULL,
    visit_date DATE NOT NULL,
    visit_type ENUM('checkup', 'emergency', 'treatment', 'surgery', 'vaccination', 'other') NOT NULL,
    diagnosis TEXT,
    symptoms TEXT,
    treatment_provided TEXT,
    medications_prescribed TEXT,
    test_results TEXT,
    follow_up_required BOOLEAN DEFAULT FALSE,
    follow_up_date DATE,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (animal_id) REFERENCES animals(animal_id) ON DELETE CASCADE,
    FOREIGN KEY (veterinarian_id) REFERENCES users(user_id),
    INDEX idx_animal (animal_id),
    INDEX idx_vet (veterinarian_id),
    INDEX idx_visit_date (visit_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE medications (
    medication_id INT PRIMARY KEY AUTO_INCREMENT,
    medical_record_id INT NOT NULL,
    medication_name VARCHAR(150) NOT NULL,
    dosage VARCHAR(100) NOT NULL,
    frequency VARCHAR(100) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE,
    administration_method VARCHAR(100),
    side_effects TEXT,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (medical_record_id) REFERENCES medical_records(medical_record_id) ON DELETE CASCADE,
    INDEX idx_medical_record (medical_record_id),
    INDEX idx_medication_name (medication_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE vaccinations (
    vaccination_id INT PRIMARY KEY AUTO_INCREMENT,
    animal_id INT NOT NULL,
    vaccine_name VARCHAR(150) NOT NULL,
    administered_by INT NOT NULL,
    administration_date DATE NOT NULL,
    next_due_date DATE,
    batch_number VARCHAR(100),
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (animal_id) REFERENCES animals(animal_id) ON DELETE CASCADE,
    FOREIGN KEY (administered_by) REFERENCES users(user_id),
    INDEX idx_animal (animal_id),
    INDEX idx_due_date (next_due_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE veterinarian_assignments (
    vet_assignment_id INT PRIMARY KEY AUTO_INCREMENT,
    animal_id INT NOT NULL,
    veterinarian_id INT NOT NULL,
    assigned_date DATE NOT NULL,
    is_primary BOOLEAN DEFAULT FALSE,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (animal_id) REFERENCES animals(animal_id) ON DELETE CASCADE,
    FOREIGN KEY (veterinarian_id) REFERENCES users(user_id) ON DELETE CASCADE,
    INDEX idx_animal (animal_id),
    INDEX idx_vet (veterinarian_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- EVENT MANAGEMENT
-- ============================================

CREATE TABLE events (
    event_id INT PRIMARY KEY AUTO_INCREMENT,
    event_name VARCHAR(200) NOT NULL,
    description TEXT,
    event_type ENUM('feeding_demonstration', 'educational_presentation', 'animal_show', 'special_exhibit', 'private_event', 'other') NOT NULL,
    location VARCHAR(200) NOT NULL,
    enclosure_id INT,
    start_datetime DATETIME NOT NULL,
    end_datetime DATETIME NOT NULL,
    capacity INT,
    status ENUM('scheduled', 'in_progress', 'completed', 'cancelled') DEFAULT 'scheduled',
    created_by INT NOT NULL,
    is_recurring BOOLEAN DEFAULT FALSE,
    recurrence_frequency ENUM('daily', 'weekly', 'monthly', 'custom'),
    recurrence_end_date DATE,
    visitor_count INT DEFAULT 0,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (created_by) REFERENCES users(user_id),
    FOREIGN KEY (enclosure_id) REFERENCES enclosures(enclosure_id) ON DELETE SET NULL,
    INDEX idx_start_date (start_datetime),
    INDEX idx_status (status),
    INDEX idx_type (event_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE event_staff_assignments (
    event_staff_id INT PRIMARY KEY AUTO_INCREMENT,
    event_id INT NOT NULL,
    staff_id INT NOT NULL,
    role VARCHAR(100),
    assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (event_id) REFERENCES events(event_id) ON DELETE CASCADE,
    FOREIGN KEY (staff_id) REFERENCES users(user_id) ON DELETE CASCADE,
    INDEX idx_event (event_id),
    INDEX idx_staff (staff_id),
    UNIQUE KEY unique_event_staff (event_id, staff_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE event_animal_assignments (
    event_animal_id INT PRIMARY KEY AUTO_INCREMENT,
    event_id INT NOT NULL,
    animal_id INT NOT NULL,
    role_in_event VARCHAR(200),
    assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (event_id) REFERENCES events(event_id) ON DELETE CASCADE,
    FOREIGN KEY (animal_id) REFERENCES animals(animal_id) ON DELETE CASCADE,
    INDEX idx_event (event_id),
    INDEX idx_animal (animal_id),
    UNIQUE KEY unique_event_animal (event_id, animal_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- FACILITY MANAGEMENT
-- ============================================

CREATE TABLE enclosure_monitoring (
    monitoring_id INT PRIMARY KEY AUTO_INCREMENT,
    enclosure_id INT NOT NULL,
    temperature DECIMAL(5,2),
    humidity DECIMAL(5,2),
    light_level INT,
    air_quality_index INT,
    water_quality_ph DECIMAL(4,2),
    water_temperature DECIMAL(5,2),
    dissolved_oxygen DECIMAL(5,2),
    ammonia_level DECIMAL(5,3),
    nitrite_level DECIMAL(5,3),
    nitrate_level DECIMAL(5,3),
    salinity DECIMAL(5,2),
    turbidity DECIMAL(5,2),
    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    sensor_status ENUM('online', 'offline', 'error') DEFAULT 'online',
    FOREIGN KEY (enclosure_id) REFERENCES enclosures(enclosure_id) ON DELETE CASCADE,
    INDEX idx_enclosure (enclosure_id),
    INDEX idx_recorded_at (recorded_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE maintenance_requests (
    maintenance_request_id INT PRIMARY KEY AUTO_INCREMENT,
    enclosure_id INT NOT NULL,
    requested_by INT NOT NULL,
    request_type ENUM('cleaning', 'repair', 'inspection', 'upgrade', 'emergency') NOT NULL,
    priority ENUM('low', 'medium', 'high', 'critical') DEFAULT 'medium',
    description TEXT NOT NULL,
    status ENUM('pending', 'in_progress', 'completed', 'cancelled') DEFAULT 'pending',
    assigned_to INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    scheduled_date DATE,
    completed_at TIMESTAMP NULL,
    completion_notes TEXT,
    FOREIGN KEY (enclosure_id) REFERENCES enclosures(enclosure_id) ON DELETE CASCADE,
    FOREIGN KEY (requested_by) REFERENCES users(user_id),
    FOREIGN KEY (assigned_to) REFERENCES users(user_id) ON DELETE SET NULL,
    INDEX idx_enclosure (enclosure_id),
    INDEX idx_status (status),
    INDEX idx_priority (priority)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- NOTIFICATION AND ALERT SYSTEM
-- ============================================

CREATE TABLE notifications (
    notification_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    notification_type ENUM('feeding', 'medical', 'event', 'maintenance', 'emergency', 'system', 'general') NOT NULL,
    priority ENUM('low', 'medium', 'high', 'critical') DEFAULT 'medium',
    title VARCHAR(200) NOT NULL,
    message TEXT NOT NULL,
    related_entity_type ENUM('animal', 'event', 'enclosure', 'feeding', 'medical', 'maintenance', 'other'),
    related_entity_id INT,
    is_read BOOLEAN DEFAULT FALSE,
    read_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    INDEX idx_user (user_id),
    INDEX idx_is_read (is_read),
    INDEX idx_type (notification_type),
    INDEX idx_priority (priority),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE emergency_alerts (
    alert_id INT PRIMARY KEY AUTO_INCREMENT,
    alert_type ENUM('animal_escape', 'medical_emergency', 'facility_emergency', 'natural_disaster', 'visitor_incident', 'other') NOT NULL,
    severity ENUM('low', 'medium', 'high', 'critical') DEFAULT 'high',
    title VARCHAR(200) NOT NULL,
    description TEXT NOT NULL,
    location VARCHAR(200),
    animal_id INT,
    enclosure_id INT,
    reported_by INT NOT NULL,
    status ENUM('active', 'in_progress', 'resolved', 'cancelled') DEFAULT 'active',
    resolved_at TIMESTAMP NULL,
    resolution_notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (animal_id) REFERENCES animals(animal_id) ON DELETE SET NULL,
    FOREIGN KEY (enclosure_id) REFERENCES enclosures(enclosure_id) ON DELETE SET NULL,
    FOREIGN KEY (reported_by) REFERENCES users(user_id),
    INDEX idx_status (status),
    INDEX idx_severity (severity),
    INDEX idx_type (alert_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE alert_acknowledgements (
    acknowledgement_id INT PRIMARY KEY AUTO_INCREMENT,
    alert_id INT NOT NULL,
    user_id INT NOT NULL,
    acknowledged_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    response_notes TEXT,
    FOREIGN KEY (alert_id) REFERENCES emergency_alerts(alert_id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    UNIQUE KEY unique_alert_user (alert_id, user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- MESSAGING AND COMMUNICATION
-- ============================================

CREATE TABLE messages (
    message_id INT PRIMARY KEY AUTO_INCREMENT,
    sender_id INT NOT NULL,
    recipient_id INT NOT NULL,
    subject VARCHAR(200),
    message_body TEXT NOT NULL,
    is_read BOOLEAN DEFAULT FALSE,
    read_at TIMESTAMP NULL,
    parent_message_id INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (sender_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (recipient_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (parent_message_id) REFERENCES messages(message_id) ON DELETE CASCADE,
    INDEX idx_sender (sender_id),
    INDEX idx_recipient (recipient_id),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- AUDIT AND LOGGING
-- ============================================

CREATE TABLE audit_logs (
    audit_log_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    user_id INT,
    action_type ENUM('create', 'read', 'update', 'delete', 'login', 'logout', 'other') NOT NULL,
    entity_type VARCHAR(100) NOT NULL,
    entity_id INT,
    action_description TEXT,
    ip_address VARCHAR(45),
    user_agent TEXT,
    old_values JSON,
    new_values JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE SET NULL,
    INDEX idx_user (user_id),
    INDEX idx_action_type (action_type),
    INDEX idx_entity (entity_type, entity_id),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE user_activity_logs (
    activity_log_id BIGINT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    activity_type VARCHAR(100) NOT NULL,
    activity_description TEXT,
    page_accessed VARCHAR(255),
    duration_seconds INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    INDEX idx_user (user_id),
    INDEX idx_activity_type (activity_type),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- REPORTS AND ANALYTICS
-- ============================================

CREATE TABLE report_templates (
    template_id INT PRIMARY KEY AUTO_INCREMENT,
    template_name VARCHAR(200) NOT NULL,
    description TEXT,
    report_type ENUM('animal_health', 'feeding', 'event_summary', 'facility', 'staff_performance', 'custom') NOT NULL,
    created_by INT NOT NULL,
    parameters JSON,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (created_by) REFERENCES users(user_id),
    INDEX idx_type (report_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE generated_reports (
    report_id INT PRIMARY KEY AUTO_INCREMENT,
    template_id INT,
    generated_by INT NOT NULL,
    report_name VARCHAR(200) NOT NULL,
    report_data JSON,
    file_path VARCHAR(500),
    start_date DATE,
    end_date DATE,
    generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (template_id) REFERENCES report_templates(template_id) ON DELETE SET NULL,
    FOREIGN KEY (generated_by) REFERENCES users(user_id),
    INDEX idx_generated_by (generated_by),
    INDEX idx_generated_at (generated_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- SYSTEM CONFIGURATION
-- ============================================

CREATE TABLE system_settings (
    setting_id INT PRIMARY KEY AUTO_INCREMENT,
    setting_key VARCHAR(100) UNIQUE NOT NULL,
    setting_value TEXT,
    setting_type ENUM('string', 'number', 'boolean', 'json') DEFAULT 'string',
    description TEXT,
    updated_by INT,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (updated_by) REFERENCES users(user_id) ON DELETE SET NULL,
    INDEX idx_key (setting_key)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE database_backups (
    backup_id INT PRIMARY KEY AUTO_INCREMENT,
    backup_name VARCHAR(200) NOT NULL,
    backup_type ENUM('full', 'incremental') DEFAULT 'full',
    file_path VARCHAR(500) NOT NULL,
    file_size_mb DECIMAL(10,2),
    status ENUM('in_progress', 'completed', 'failed') DEFAULT 'completed',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- SCHEDULES AND TASKS
-- ============================================

CREATE TABLE staff_schedules (
    schedule_id INT PRIMARY KEY AUTO_INCREMENT,
    staff_id INT NOT NULL,
    schedule_date DATE NOT NULL,
    shift_start TIME NOT NULL,
    shift_end TIME NOT NULL,
    shift_type ENUM('morning', 'afternoon', 'evening', 'night', 'full_day') NOT NULL,
    assigned_area VARCHAR(200),
    notes TEXT,
    created_by INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (staff_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (created_by) REFERENCES users(user_id),
    INDEX idx_staff (staff_id),
    INDEX idx_date (schedule_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE tasks (
    task_id INT PRIMARY KEY AUTO_INCREMENT,
    assigned_to INT NOT NULL,
    created_by INT NOT NULL,
    task_type ENUM('feeding', 'cleaning', 'medical', 'maintenance', 'event', 'administrative', 'other') NOT NULL,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    priority ENUM('low', 'medium', 'high', 'critical') DEFAULT 'medium',
    status ENUM('pending', 'in_progress', 'completed', 'cancelled') DEFAULT 'pending',
    due_date DATE,
    due_time TIME,
    related_entity_type ENUM('animal', 'enclosure', 'event', 'other'),
    related_entity_id INT,
    completed_at TIMESTAMP NULL,
    completion_notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (assigned_to) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (created_by) REFERENCES users(user_id),
    INDEX idx_assigned_to (assigned_to),
    INDEX idx_status (status),
    INDEX idx_due_date (due_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- USER PREFERENCES AND SETTINGS
-- ============================================

CREATE TABLE user_preferences (
    preference_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    language VARCHAR(10) DEFAULT 'en',
    theme VARCHAR(50) DEFAULT 'light',
    notifications_enabled BOOLEAN DEFAULT TRUE,
    email_notifications BOOLEAN DEFAULT TRUE,
    push_notifications BOOLEAN DEFAULT TRUE,
    dashboard_layout JSON,
    timezone VARCHAR(50) DEFAULT 'UTC',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    UNIQUE KEY unique_user (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- TRAINING AND DOCUMENTATION
-- ============================================

CREATE TABLE training_modules (
    module_id INT PRIMARY KEY AUTO_INCREMENT,
    module_name VARCHAR(200) NOT NULL,
    module_type ENUM('onboarding', 'role_specific', 'system_update', 'emergency_protocol', 'other') NOT NULL,
    target_role ENUM('all', 'veterinarian', 'animal_handler', 'event_coordinator', 'facility_manager', 'admin'),
    description TEXT,
    content TEXT,
    video_url VARCHAR(500),
    duration_minutes INT,
    is_mandatory BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_type (module_type),
    INDEX idx_role (target_role)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE user_training_progress (
    progress_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    module_id INT NOT NULL,
    status ENUM('not_started', 'in_progress', 'completed') DEFAULT 'not_started',
    progress_percentage INT DEFAULT 0,
    started_at TIMESTAMP NULL,
    completed_at TIMESTAMP NULL,
    score INT,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (module_id) REFERENCES training_modules(module_id) ON DELETE CASCADE,
    UNIQUE KEY unique_user_module (user_id, module_id),
    INDEX idx_user (user_id),
    INDEX idx_module (module_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- COMPLIANCE AND REGULATIONS
-- ============================================

CREATE TABLE compliance_records (
    compliance_id INT PRIMARY KEY AUTO_INCREMENT,
    record_type ENUM('animal_welfare', 'health_standard', 'transfer_permit', 'license', 'certification', 'other') NOT NULL,
    regulation_name VARCHAR(200) NOT NULL,
    regulation_body VARCHAR(200),
    animal_id INT,
    status ENUM('compliant', 'pending', 'non_compliant', 'expired') DEFAULT 'pending',
    issue_date DATE,
    expiration_date DATE,
    document_url VARCHAR(500),
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (animal_id) REFERENCES animals(animal_id) ON DELETE CASCADE,
    INDEX idx_animal (animal_id),
    INDEX idx_status (status),
    INDEX idx_expiration (expiration_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- VIEWS FOR COMMON QUERIES
-- ============================================

-- View: Active Animals with their handlers
CREATE VIEW v_active_animals AS
SELECT 
    a.animal_id,
    a.name AS animal_name,
    s.common_name AS species_name,
    e.name AS enclosure_name,
    e.status AS enclosure_status,
    GROUP_CONCAT(DISTINCT CONCAT(u.first_name, ' ', u.last_name) SEPARATOR ', ') AS handlers,
    a.rfid_tag,
    a.date_of_birth,
    a.created_at
FROM animals a
LEFT JOIN species s ON a.species_id = s.species_id
LEFT JOIN enclosures e ON a.enclosure_id = e.enclosure_id
LEFT JOIN animal_handlers_assignments aha ON a.animal_id = aha.animal_id
LEFT JOIN users u ON aha.handler_id = u.user_id
WHERE a.is_active = TRUE
GROUP BY a.animal_id, a.name, s.common_name, e.name, e.status, a.rfid_tag, a.date_of_birth, a.created_at;

-- View: Upcoming Events
CREATE VIEW v_upcoming_events AS
SELECT 
    e.event_id,
    e.event_name,
    e.event_type,
    e.location,
    e.start_datetime,
    e.end_datetime,
    e.capacity,
    e.visitor_count,
    e.status,
    GROUP_CONCAT(DISTINCT CONCAT(u.first_name, ' ', u.last_name) SEPARATOR ', ') AS staff_assigned,
    COUNT(DISTINCT ea.animal_id) AS animals_count
FROM events e
LEFT JOIN event_staff_assignments es ON e.event_id = es.event_id
LEFT JOIN users u ON es.staff_id = u.user_id
LEFT JOIN event_animal_assignments ea ON e.event_id = ea.event_id
WHERE e.start_datetime >= CURDATE() AND e.status IN ('scheduled', 'in_progress')
GROUP BY e.event_id, e.event_name, e.event_type, e.location, e.start_datetime, e.end_datetime, e.capacity, e.visitor_count, e.status
ORDER BY e.start_datetime;

-- View: Overdue Medical Checkups
CREATE VIEW v_overdue_medical_checkups AS
SELECT 
    a.animal_id,
    a.name AS animal_name,
    s.common_name AS species,
    MAX(mr.visit_date) AS last_checkup_date,
    DATEDIFF(CURDATE(), MAX(mr.visit_date)) AS days_since_checkup
FROM animals a
LEFT JOIN species s ON a.species_id = s.species_id
LEFT JOIN medical_records mr ON a.animal_id = mr.animal_id
WHERE a.is_active = TRUE
GROUP BY a.animal_id, a.name, s.common_name
HAVING days_since_checkup > 180 OR last_checkup_date IS NULL;

-- View: Enclosures Needing Maintenance
CREATE VIEW v_enclosures_needing_maintenance AS
SELECT 
    e.enclosure_id,
    e.name AS enclosure_name,
    e.status,
    e.last_cleaning_date,
    DATEDIFF(CURDATE(), e.last_cleaning_date) AS days_since_cleaning,
    COUNT(mr.maintenance_request_id) AS pending_requests
FROM enclosures e
LEFT JOIN maintenance_requests mr ON e.enclosure_id = mr.enclosure_id AND mr.status IN ('pending', 'in_progress')
WHERE e.status = 'active'
GROUP BY e.enclosure_id, e.name, e.status, e.last_cleaning_date
HAVING days_since_cleaning > e.cleaning_frequency_days OR pending_requests > 0;

-- ============================================
-- INDEXES FOR PERFORMANCE OPTIMIZATION
-- ============================================

-- Additional composite indexes for common queries
CREATE INDEX idx_animal_species_enclosure ON animals(species_id, enclosure_id);
CREATE INDEX idx_feeding_animal_date ON feeding_logs(animal_id, feeding_date);
CREATE INDEX idx_medical_animal_date ON medical_records(animal_id, visit_date);
CREATE INDEX idx_event_datetime_status ON events(start_datetime, status);
CREATE INDEX idx_notification_user_read ON notifications(user_id, is_read, created_at);
CREATE INDEX idx_task_assigned_status ON tasks(assigned_to, status, due_date);

-- ============================================
-- INITIAL DATA / DEFAULT VALUES
-- ============================================

-- Insert default system settings
INSERT INTO system_settings (setting_key, setting_value, setting_type, description) VALUES
('system_name', 'PawPortal', 'string', 'Name of the zoo management system'),
('uptime_requirement', '99.9', 'number', 'Required system uptime percentage'),
('backup_frequency_hours', '48', 'number', 'Hours between automatic database backups'),
('session_timeout_minutes', '30', 'number', 'User session timeout in minutes'),
('max_login_attempts', '5', 'number', 'Maximum failed login attempts before lockout'),
('notification_retention_days', '90', 'number', 'Days to retain old notifications'),
('audit_log_retention_days', '365', 'number', 'Days to retain audit logs');

-- ============================================
-- TRIGGERS FOR AUTOMATION
-- ============================================

DELIMITER //

-- Trigger: Create user preferences on user creation
CREATE TRIGGER after_user_insert
AFTER INSERT ON users
FOR EACH ROW
BEGIN
    INSERT INTO user_preferences (user_id) VALUES (NEW.user_id);
END//

-- Trigger: Log animal updates
CREATE TRIGGER after_animal_update
AFTER UPDATE ON animals
FOR EACH ROW
BEGIN
    INSERT INTO audit_logs (user_id, action_type, entity_type, entity_id, action_description, old_values, new_values)
    VALUES (
        NULL,
        'update',
        'animal',
        NEW.animal_id,
        CONCAT('Animal ', NEW.name, ' was updated'),
        JSON_OBJECT('name', OLD.name, 'enclosure_id', OLD.enclosure_id, 'current_weight', OLD.current_weight),
        JSON_OBJECT('name', NEW.name, 'enclosure_id', NEW.enclosure_id, 'current_weight', NEW.current_weight)
    );
END//

-- Trigger: Send notification for overdue feeding
CREATE TRIGGER check_feeding_schedule
AFTER INSERT ON feeding_schedules
FOR EACH ROW
BEGIN
    IF NEW.assigned_handler_id IS NOT NULL THEN
        INSERT INTO notifications (user_id, notification_type, priority, title, message, related_entity_type, related_entity_id)
        SELECT 
            NEW.assigned_handler_id,
            'feeding',
            'medium',
            'New Feeding Schedule Assigned',
            CONCAT('You have been assigned a new feeding schedule for animal ID: ', NEW.animal_id),
            'feeding',
            NEW.feeding_schedule_id;
    END IF;
END//

-- Trigger: Alert when enclosure monitoring shows critical values
CREATE TRIGGER check_enclosure_conditions
AFTER INSERT ON enclosure_monitoring
FOR EACH ROW
BEGIN
    DECLARE enclosure_name_var VARCHAR(150);
    DECLARE temp_min DECIMAL(5,2);
    DECLARE temp_max DECIMAL(5,2);
    
    SELECT name, temperature_min, temperature_max INTO enclosure_name_var, temp_min, temp_max
    FROM enclosures WHERE enclosure_id = NEW.enclosure_id;
    
    IF NEW.temperature IS NOT NULL AND (NEW.temperature < temp_min OR NEW.temperature > temp_max) THEN
        INSERT INTO emergency_alerts (alert_type, severity, title, description, enclosure_id, reported_by, status)
        VALUES (
            'facility_emergency',
            'high',
            CONCAT('Critical Temperature in ', enclosure_name_var),
            CONCAT('Temperature reading of ', NEW.temperature, '°C is outside acceptable range (', temp_min, '-', temp_max, '°C)'),
            NEW.enclosure_id,
            1, -- System user
            'active'
        );
    END IF;
END//

DELIMITER ;

-- ============================================
-- STORED PROCEDURES
-- ============================================

DELIMITER //

-- Procedure: Get animal health summary
CREATE PROCEDURE sp_get_animal_health_summary(IN p_animal_id INT)
BEGIN
    SELECT 
        a.animal_id,
        a.name AS animal_name,
        s.common_name AS species,
        COUNT(DISTINCT mr.medical_record_id) AS total_visits,
        MAX(mr.visit_date) AS last_visit_date,
        COUNT(DISTINCT v.vaccination_id) AS total_vaccinations,
        MAX(v.administration_date) AS last_vaccination_date,
        a.current_weight,
        a.weight_unit
    FROM animals a
    LEFT JOIN species s ON a.species_id = s.species_id
    LEFT JOIN medical_records mr ON a.animal_id = mr.animal_id
    LEFT JOIN vaccinations v ON a.animal_id = v.animal_id
    WHERE a.animal_id = p_animal_id
    GROUP BY a.animal_id, a.name, s.common_name, a.current_weight, a.weight_unit;
END//

-- Procedure: Get staff schedule for date range
CREATE PROCEDURE sp_get_staff_schedule(IN p_staff_id INT, IN p_start_date DATE, IN p_end_date DATE)
BEGIN
    SELECT 
        ss.schedule_date,
        ss.shift_start,
        ss.shift_end,
        ss.shift_type,
        ss.assigned_area,
        ss.notes
    FROM staff_schedules ss
    WHERE ss.staff_id = p_staff_id
    AND ss.schedule_date BETWEEN p_start_date AND p_end_date
    ORDER BY ss.schedule_date, ss.shift_start;
END//

-- Procedure: Generate monthly animal care report
CREATE PROCEDURE sp_monthly_animal_care_report(IN p_year INT, IN p_month INT)
BEGIN
    SELECT 
        a.animal_id,
        a.name AS animal_name,
        s.common_name AS species,
        COUNT(DISTINCT fl.feeding_log_id) AS feedings_count,
        COUNT(DISTINCT mr.medical_record_id) AS medical_visits,
        AVG(fl.food_consumed_percentage) AS avg_food_consumption
    FROM animals a
    LEFT JOIN species s ON a.species_id = s.species_id
    LEFT JOIN feeding_logs fl ON a.animal_id = fl.animal_id 
        AND YEAR(fl.feeding_date) = p_year 
        AND MONTH(fl.feeding_date) = p_month
    LEFT JOIN medical_records mr ON a.animal_id = mr.animal_id 
        AND YEAR(mr.visit_date) = p_year 
        AND MONTH(mr.visit_date) = p_month
    WHERE a.is_active = TRUE
    GROUP BY a.animal_id, a.name, s.common_name
    ORDER BY a.name;
END//

DELIMITER ;

-- This schema supports all major features of PawPortal:
-- 1. User Management & Authentication (Role-based access control)
-- 2. Animal Management (Profiles, assignments, species data)
-- 3. Feeding Management (Schedules, logs, inventory)
-- 4. Medical Management (Health records, medications, vaccinations)
-- 5. Event Management (Scheduling, staff/animal assignments)
-- 6. Facility Management (Enclosures, monitoring, maintenance)
-- 7. Notification System (Real-time alerts and messages)
-- 8. Audit Logging (Transaction and activity tracking)
-- 9. Reports & Analytics (Templates and generated reports)
-- 10. Scheduling & Tasks (Staff schedules and task management)
-- 11. Training & Documentation (Modules and progress tracking)
-- 12. Compliance & Regulations (Animal welfare tracking)

