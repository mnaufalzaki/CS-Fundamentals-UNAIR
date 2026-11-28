CREATE DATABASE IF NOT EXISTS penjualan;
USE penjualan;

DROP TABLE IF EXISTS pelanggan;
DROP TABLE IF EXISTS kota;

CREATE TABLE kota (
    idkota INT AUTO_INCREMENT PRIMARY KEY,
    namakota VARCHAR(50) NOT NULL
);

CREATE TABLE pelanggan (
    no_pel INT AUTO_INCREMENT PRIMARY KEY,
    nama VARCHAR(50) NOT NULL,
    gender CHAR(1) NOT NULL,
    alamat VARCHAR(100) NOT NULL,
    idkotalahir INT NOT NULL,
    tanggal_lahir DATE NOT NULL,
    idkotaalamat INT NOT NULL,
    CONSTRAINT fk_pelanggan_kota_lahir
        FOREIGN KEY (idkotalahir) REFERENCES kota(idkota),
    CONSTRAINT fk_pelanggan_kota_alamat
        FOREIGN KEY (idkotaalamat) REFERENCES kota(idkota)
);

INSERT INTO kota (namakota) VALUES
('Surabaya'),
('Sidoarjo'),
('Gresik'),
('Malang'),
('Jakarta'),
('Bandung'),
('Solo');

INSERT INTO pelanggan (nama, gender, alamat, idkotalahir, tanggal_lahir, idkotaalamat) VALUES
('Andi Pratama', 'L', 'Jl. Mawar No. 10', 1, '2002-04-12', 2),
('Siti Aminah', 'P', 'Jl. Melati No. 5', 4, '2001-09-25', 1),
('Budi Santoso', 'L', 'Jl. Kenanga No. 8', 5, '2000-01-18', 6);
