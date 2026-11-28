<?php
include "koneksi.php";

// Mengambil data pelanggan dan nama kota dengan JOIN
$sql = "SELECT pelanggan.no_pel, pelanggan.nama, pelanggan.gender, pelanggan.alamat,
               kota_lahir.namakota AS kota_lahir,
               pelanggan.tanggal_lahir,
               kota_alamat.namakota AS kota_alamat
        FROM pelanggan
        LEFT JOIN kota AS kota_lahir ON pelanggan.idkotalahir = kota_lahir.idkota
        LEFT JOIN kota AS kota_alamat ON pelanggan.idkotaalamat = kota_alamat.idkota
        ORDER BY pelanggan.no_pel ASC";
$hasil = mysqli_query($kon, $sql);
?>
<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Data Pelanggan</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <div class="container">
        <h1>Aplikasi Manajemen Data Pelanggan</h1>

        <?php if (isset($_GET["pesan"])) { ?>
            <div class="pesan-sukses">
                <?php echo htmlspecialchars($_GET["pesan"]); ?>
            </div>
        <?php } ?>

        <div class="bar-atas">
            <h2>Daftar Pelanggan</h2>
            <a class="tombol tombol-tambah" href="newpelanggan.php">Tambah Pelanggan</a>
        </div>

        <table>
            <thead>
                <tr>
                    <th>No</th>
                    <th>Nama Pelanggan</th>
                    <th>Gender</th>
                    <th>Alamat</th>
                    <th>Kota Lahir</th>
                    <th>Tanggal Lahir</th>
                    <th>Kota Alamat</th>
                    <th>Aksi</th>
                </tr>
            </thead>
            <tbody>
                <?php
                $no = 1;
                if (mysqli_num_rows($hasil) > 0) {
                    while ($data = mysqli_fetch_assoc($hasil)) {
                ?>
                    <tr>
                        <td><?php echo $no++; ?></td>
                        <td><?php echo htmlspecialchars($data["nama"]); ?></td>
                        <td><?php echo htmlspecialchars($data["gender"]); ?></td>
                        <td><?php echo htmlspecialchars($data["alamat"]); ?></td>
                        <td><?php echo htmlspecialchars($data["kota_lahir"]); ?></td>
                        <td><?php echo htmlspecialchars($data["tanggal_lahir"]); ?></td>
                        <td><?php echo htmlspecialchars($data["kota_alamat"]); ?></td>
                        <td class="aksi">
                            <a class="tombol tombol-edit" href="updatepelanggan.php?no_pel=<?php echo $data["no_pel"]; ?>">Edit</a>
                            <a class="tombol tombol-delete" href="deletepelanggan.php?no_pel=<?php echo $data["no_pel"]; ?>" onclick="return confirm('Yakin ingin menghapus data ini?')">Delete</a>
                        </td>
                    </tr>
                <?php
                    }
                } else {
                ?>
                    <tr>
                        <td colspan="8" class="data-kosong">Belum ada data pelanggan.</td>
                    </tr>
                <?php } ?>
            </tbody>
        </table>
    </div>
</body>
</html>
