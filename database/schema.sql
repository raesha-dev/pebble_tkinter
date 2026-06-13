CREATE DATABASE IF NOT EXISTS pebble_db;
USE pebble_db;

CREATE TABLE IF NOT EXISTS User (
  user_id INT AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(60) UNIQUE NOT NULL,
  password VARCHAR(255) NOT NULL,
  role VARCHAR(30) NOT NULL,
  linked_id INT
);

CREATE TABLE IF NOT EXISTS Guardian (
  guardian_id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(120) NOT NULL,
  contact VARCHAR(40),
  type VARCHAR(40)
);

CREATE TABLE IF NOT EXISTS Locality (
  locality_id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(120) NOT NULL,
  region VARCHAR(120)
);

CREATE TABLE IF NOT EXISTS Health_Worker (
  worker_id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(120) NOT NULL,
  contact VARCHAR(40),
  role VARCHAR(40),
  locality_id INT,
  FOREIGN KEY (locality_id) REFERENCES Locality(locality_id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS Child (
  child_id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(120) NOT NULL,
  dob DATE NOT NULL,
  gender VARCHAR(10),
  blood_group VARCHAR(8),
  category VARCHAR(30),
  guardian_id INT,
  locality_id INT,
  FOREIGN KEY (guardian_id) REFERENCES Guardian(guardian_id) ON DELETE SET NULL,
  FOREIGN KEY (locality_id) REFERENCES Locality(locality_id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS Vaccine (
  vaccine_id INT AUTO_INCREMENT PRIMARY KEY,
  vaccine_name VARCHAR(80) NOT NULL,
  recommended_age INT NOT NULL
);

CREATE TABLE IF NOT EXISTS Vaccination_Record (
  record_id INT AUTO_INCREMENT PRIMARY KEY,
  child_id INT NOT NULL,
  vaccine_id INT NOT NULL,
  date_given DATE,
  status VARCHAR(20),
  proof_image VARCHAR(255),
  notes TEXT,
  FOREIGN KEY (child_id) REFERENCES Child(child_id) ON DELETE CASCADE,
  FOREIGN KEY (vaccine_id) REFERENCES Vaccine(vaccine_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS QR_Identity (
  qr_id INT AUTO_INCREMENT PRIMARY KEY,
  child_id INT NOT NULL,
  qr_code VARCHAR(255),
  FOREIGN KEY (child_id) REFERENCES Child(child_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS AI_Insights (
  insight_id INT AUTO_INCREMENT PRIMARY KEY,
  child_id INT NOT NULL,
  risk_level VARCHAR(20),
  prediction TEXT,
  FOREIGN KEY (child_id) REFERENCES Child(child_id) ON DELETE CASCADE
);
