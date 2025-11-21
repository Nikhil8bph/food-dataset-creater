CREATE DATABASE IF NOT EXISTS food_nutrition CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE food_nutrition;

CREATE TABLE IF NOT EXISTS foods (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    brand VARCHAR(100),
    category VARCHAR(100),
    description TEXT,
    serving_size DECIMAL(10,2) NOT NULL DEFAULT 100.00,
    serving_unit ENUM('g', 'ml') DEFAULT 'g',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_name (name),
    INDEX idx_category (category)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS macronutrients (
    id INT AUTO_INCREMENT PRIMARY KEY,
    food_id INT NOT NULL,
    calories DECIMAL(8,2) NOT NULL,
    protein_g DECIMAL(8,2) NOT NULL DEFAULT 0.00,
    carbs_g DECIMAL(8,2) NOT NULL DEFAULT 0.00,
    fat_g DECIMAL(8,2) NOT NULL DEFAULT 0.00,
    fiber_g DECIMAL(8,2),
    sugar_g DECIMAL(8,2),
    saturated_fat_g DECIMAL(8,2),
    trans_fat_g DECIMAL(8,2),
    cholesterol_mg DECIMAL(8,2),
    per_100_unit ENUM('g', 'ml') NOT NULL DEFAULT 'g',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (food_id) REFERENCES foods(id) ON DELETE CASCADE,
    INDEX idx_food (food_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS micronutrients (
    id INT AUTO_INCREMENT PRIMARY KEY,
    food_id INT NOT NULL,
    vitamin_a_mcg DECIMAL(10,2),
    vitamin_c_mg DECIMAL(10,2),
    vitamin_d_mcg DECIMAL(10,2),
    calcium_mg DECIMAL(10,2),
    iron_mg DECIMAL(10,2),
    potassium_mg DECIMAL(10,2),
    sodium_mg DECIMAL(10,2),
    per_100_unit ENUM('g', 'ml') NOT NULL DEFAULT 'g',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (food_id) REFERENCES foods(id) ON DELETE CASCADE,
    INDEX idx_food (food_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS data_sources (
    id INT AUTO_INCREMENT PRIMARY KEY,
    food_id INT NOT NULL,
    source_name VARCHAR(100) NOT NULL,
    source_url VARCHAR(1024),
    source_type ENUM('scraped', 'api', 'manual') NOT NULL,
    extraction_method ENUM('ollama', 'regex', 'structured', 'manual') DEFAULT 'ollama',
    model_used VARCHAR(50),
    scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (food_id) REFERENCES foods(id) ON DELETE CASCADE,
    INDEX idx_food (food_id)
) ENGINE=InnoDB;
