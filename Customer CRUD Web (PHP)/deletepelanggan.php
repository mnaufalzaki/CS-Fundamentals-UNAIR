<?php
include "koneksi.php";

// Menghapus data berdasarkan no_pel
if (isset($_GET["no_pel"])) {
    $no_pel = (int) $_GET["no_pel"];
    $sql = "DELETE FROM pelanggan WHERE no_pel = '$no_pel'";
    mysqli_query($kon, $sql);
}

header("Location: index.php?pesan=Delete%20data%20berhasil");
exit;
?>
