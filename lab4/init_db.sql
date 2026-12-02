-- Налаштування користувача та бази даних PostgreSQL для лабораторної роботи 4
CREATE USER python_lect WITH PASSWORD 'python';
CREATE DATABASE adfed OWNER python_lect;
GRANT ALL PRIVILEGES ON DATABASE adfed TO python_lect;
