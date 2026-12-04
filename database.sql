CREATE DATABASE IF NOT EXISTS toko_kaos CHARACTER SET utf8mb4;
USE toko_kaos;

CREATE TABLE users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100) NOT NULL,
  email VARCHAR(100) NOT NULL UNIQUE,
  password VARCHAR(255) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE products (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100) NOT NULL,
  description TEXT,
  price INT NOT NULL,
  color VARCHAR(7) NOT NULL DEFAULT '#1B2A41',
  stock INT NOT NULL DEFAULT 0
);
CREATE TABLE orders (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  recipient VARCHAR(100), phone VARCHAR(20), address TEXT,
  city VARCHAR(60), postal_code VARCHAR(10),
  courier VARCHAR(30), shipping_cost INT, total INT,
  status ENUM('menunggu_pembayaran','dibayar','dikirim','selesai') DEFAULT 'menunggu_pembayaran',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id)
);
CREATE TABLE order_items (
  id INT AUTO_INCREMENT PRIMARY KEY,
  order_id INT NOT NULL, product_id INT NOT NULL,
  size VARCHAR(5), qty INT, price INT,
  FOREIGN KEY (order_id) REFERENCES orders(id),
  FOREIGN KEY (product_id) REFERENCES products(id)
);
CREATE TABLE payments (
  id INT AUTO_INCREMENT PRIMARY KEY,
  order_id INT NOT NULL, method VARCHAR(30), amount INT,
  paid_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (order_id) REFERENCES orders(id)
);
INSERT INTO products (name, description, price, color, stock) VALUES
('Kaos Polos Hitam','Cotton combed 30s, potongan regular.',69000,'#1B1B1F',50),
('Kaos Polos Putih','Cotton combed 30s, adem untuk harian.',69000,'#EDEDED',50),
('Kaos Navy Oversize','Potongan longgar, bahan tebal 24s.',89000,'#1B2A41',30),
('Kaos Hijau Sage','Warna kalem, jahitan rantai di bahu.',79000,'#8FA58B',40),
('Kaos Biru Cobalt','Cotton combed 30s, sablon ringan.',79000,'#2F5BEA',35),
('Kaos Abu Melange','Bahan melange lembut, tidak mudah kusut.',75000,'#A7ADB5',45);