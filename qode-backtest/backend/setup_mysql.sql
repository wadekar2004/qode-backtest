-- Run this once as the MySQL root user to provision the app's database/user.
-- mysql -u root -p < setup_mysql.sql

CREATE DATABASE IF NOT EXISTS qode_backtest CHARACTER SET utf8mb4;
CREATE USER IF NOT EXISTS 'qode'@'localhost' IDENTIFIED BY 'qodepass';
GRANT ALL PRIVILEGES ON qode_backtest.* TO 'qode'@'localhost';
FLUSH PRIVILEGES;
