CREATE DATABASE IF NOT EXISTS stocksync_db;
USE stocksync_db;

CREATE TABLE IF NOT EXISTS productos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    stock INT NOT NULL
);

-- Nueva tabla para el Caso de Uso de Auditoría
CREATE TABLE IF NOT EXISTS historial_movimientos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    producto_id INT,
    tipo_movimiento VARCHAR(20),
    cantidad INT,
    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    movimiento_inusual BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (producto_id) REFERENCES productos(id) ON DELETE CASCADE
);

-- Datos iniciales
INSERT INTO productos (nombre, stock) VALUES ('Laptop ASUS ROG Strix', 15);
INSERT INTO productos (nombre, stock) VALUES ('Laptop Dell XPS 13', 20);
INSERT INTO productos (nombre, stock) VALUES ('Laptop MacBook Pro 16', 12);
INSERT INTO productos (nombre, stock) VALUES ('Laptop Lenovo Legion 5', 18);
INSERT INTO productos (nombre, stock) VALUES ('Laptop HP Omen', 25);
