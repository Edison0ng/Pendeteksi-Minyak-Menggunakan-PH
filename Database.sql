CREATE DATABASE db_minyak_goreng;
USE db_minyak_goreng;

CREATE TABLE riwayat_uji (
    id INT AUTO_INCREMENT PRIMARY KEY,
    merek_minyak VARCHAR(100),
    nilai_ph DECIMAL(4,2),
    nilai_adc_kejernihan INT,
    hasil_keputusan VARCHAR(20), -- Contoh: Bagus, Sedang, Jelek
    tanggal_uji TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

 'seterusnya bisa dilihat database di xampp'
