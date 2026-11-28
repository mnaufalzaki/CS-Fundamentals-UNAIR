<?php
include "koneksi.php";

// Simpan data saat form dikirim
if (isset($_POST["simpan"])) {
    $nama = mysqli_real_escape_string($kon, $_POST["nama"]);
    $gender = mysqli_real_escape_string($kon, $_POST["gender"]);
    $alamat = mysqli_real_escape_string($kon, $_POST["alamat"]);
    $idkotalahir = (int) $_POST["idkotalahir"];
    $tanggal_lahir = mysqli_real_escape_string($kon, $_POST["tanggal_lahir"]);
    $idkotaalamat = (int) $_POST["idkotaalamat"];

    $sql = "INSERT INTO pelanggan (nama, gender, alamat, idkotalahir, tanggal_lahir, idkotaalamat)
            VALUES ('$nama', '$gender', '$alamat', '$idkotalahir', '$tanggal_lahir', '$idkotaalamat')";
    $hasil = mysqli_query($kon, $sql);

    if ($hasil) {
        header("Location: index.php?pesan=Insert%20data%20berhasil");
        exit;
    } else {
        $error = "Data gagal disimpan: " . mysqli_error($kon);
    }
}

// Mengambil data kota untuk dropdown
$data_kota = mysqli_query($kon, "SELECT * FROM kota ORDER BY namakota ASC");
?>
<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Tambah Pelanggan</title>
    <link rel="stylesheet" href="style.css">
    <script src="script.js"></script>
</head>
<body>
    <div class="container form-container">
        <h1>Tambah Data Pelanggan</h1>

        <?php if (isset($error)) { ?>
            <div class="pesan-error"><?php echo htmlspecialchars($error); ?></div>
        <?php } ?>

        <form name="formPelanggan" method="post" action="" onsubmit="return validasiForm()">
            <div class="form-group">
                <label for="nama">Nama</label>
                <input type="text" id="nama" name="nama">
            </div>

            <div class="form-group">
                <label for="gender">Gender</label>
                <select id="gender" name="gender">
                    <option value="">-- Pilih Gender --</option>
                    <option value="L">L</option>
                    <option value="P">P</option>
                </select>
            </div>

            <div class="form-group">
                <label for="alamat">Alamat</label>
                <textarea id="alamat" name="alamat" rows="4"></textarea>
            </div>

            <div class="form-group">
                <label for="idkotalahir">Kota Lahir</label>
                <select id="idkotalahir" name="idkotalahir">
                    <option value="">-- Pilih Kota Lahir --</option>
                    <?php while ($kota = mysqli_fetch_assoc($data_kota)) { ?>
                        <option value="<?php echo $kota["idkota"]; ?>">
                            <?php echo htmlspecialchars($kota["namakota"]); ?>
                        </option>
                    <?php } ?>
                </select>
            </div>

            <div class="form-group">
                <label for="tanggal_lahir">Tanggal Lahir</label>
                <input type="date" id="tanggal_lahir" name="tanggal_lahir">
            </div>

            <div class="form-group">
                <label for="idkotaalamat">Kota Alamat</label>
                <select id="idkotaalamat" name="idkotaalamat">
                    <option value="">-- Pilih Kota Alamat --</option>
                    <?php
                    mysqli_data_seek($data_kota, 0);
                    while ($kota = mysqli_fetch_assoc($data_kota)) {
                    ?>
                        <option value="<?php echo $kota["idkota"]; ?>">
                            <?php echo htmlspecialchars($kota["namakota"]); ?>
                        </option>
                    <?php } ?>
                </select>
            </div>

            <div class="form-aksi">
                <button type="submit" name="simpan" class="tombol tombol-tambah">Simpan</button>
                <a href="index.php" class="tombol tombol-batal">Kembali</a>
            </div>
        </form>
    </div>
</body>
</html>
