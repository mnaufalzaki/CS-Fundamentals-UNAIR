<?php
// Koneksi database MySQL menggunakan mysqli procedural
$host = "localhost";
$user = "root";
$password = "";
$database = "penjualan";

$kon = mysqli_connect($host, $user, $password, $database);

// Cek koneksi
if (!$kon) {
    die("Koneksi database gagal: " . mysqli_connect_error());
}
?>
