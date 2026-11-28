<?php
include "koneksi.php";

$no_pel = isset($_GET["no_pel"]) ? (int) $_GET["no_pel"] : 0;

// Update data saat form dikirim
if (isset($_POST["update"])) {
    $no_pel = (int) $_POST["no_pel"];
    $nama = mysqli_real_escape_string($kon, $_POST["nama"]);
    $gender = mysqli_real_escape_string($kon, $_POST["gender"]);
    $alamat = mysqli_real_escape_string($kon, $_POST["alamat"]);
    $idkotalahir = (int) $_POST["idkotalahir"];
    $tanggal_lahir = mysqli_real_escape_string($kon, $_POST["tanggal_lahir"]);
    $idkotaalamat = (int) $_POST["idkotaalamat"];

    $sql = "UPDATE pelanggan SET
                nama = '$nama',
                gender = '$gender',
                alamat = '$alamat',
                idkotalahir = '$idkotalahir',
                tanggal_lahir = '$tanggal_lahir',
                idkotaalamat = '$idkotaalamat'
            WHERE no_pel = '$no_pel'";
    $hasil = mysqli_query($kon, $sql);

    if ($hasil) {
        header("Location: index.php?pesan=Update%20data%20berhasil");
        exit;
    } else {
        $error = "Data gagal diupdate: " . mysqli_error($kon);
    }
}

// Mengambil data pelanggan lama
$query_pelanggan = mysqli_query($kon, "SELECT * FROM pelanggan WHERE no_pel = '$no_pel'");
$pelanggan = mysqli_fetch_assoc($query_pelanggan);

if (!$pelanggan) {
    header("Location: index.php?pesan=Data%20pelanggan%20tidak%20ditemukan");
    exit;
}

// Mengambil data kota untuk dropdown
$data_kota = mysqli_query($kon, "SELECT * FROM kota ORDER BY namakota ASC");
?>
<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Edit Pelanggan</title>
    <link rel="stylesheet" href="style.css">
    <script src="script.js"></script>
</head>
<body>
    <div class="container form-container">
        <h1>Edit Data Pelanggan</h1>

        <?php if (isset($error)) { ?>
            <div class="pesan-error"><?php echo htmlspecialchars($error); ?></div>
        <?php } ?>

        <form name="formPelanggan" method="post" action="" onsubmit="return validasiForm()">
            <input type="hidden" name="no_pel" value="<?php echo $pelanggan["no_pel"]; ?>">

            <div class="form-group">
                <label for="nama">Nama</label>
                <input type="text" id="nama" name="nama" value="<?php echo htmlspecialchars($pelanggan["nama"]); ?>">
            </div>

            <div class="form-group">
                <label for="gender">Gender</label>
                <select id="gender" name="gender">
                    <option value="">-- Pilih Gender --</option>
                    <option value="L" <?php if ($pelanggan["gender"] == "L") echo "selected"; ?>>L</option>
                    <option value="P" <?php if ($pelanggan["gender"] == "P") echo "selected"; ?>>P</option>
                </select>
            </div>

            <div class="form-group">
                <label for="alamat">Alamat</label>
                <textarea id="alamat" name="alamat" rows="4"><?php echo htmlspecialchars($pelanggan["alamat"]); ?></textarea>
            </div>

            <div class="form-group">
                <label for="idkotalahir">Kota Lahir</label>
                <select id="idkotalahir" name="idkotalahir">
                    <option value="">-- Pilih Kota Lahir --</option>
                    <?php while ($kota = mysqli_fetch_assoc($data_kota)) { ?>
                        <option value="<?php echo $kota["idkota"]; ?>" <?php if ($pelanggan["idkotalahir"] == $kota["idkota"]) echo "selected"; ?>>
                            <?php echo htmlspecialchars($kota["namakota"]); ?>
                        </option>
                    <?php } ?>
                </select>
            </div>

            <div class="form-group">
                <label for="tanggal_lahir">Tanggal Lahir</label>
                <input type="date" id="tanggal_lahir" name="tanggal_lahir" value="<?php echo htmlspecialchars($pelanggan["tanggal_lahir"]); ?>">
            </div>

            <div class="form-group">
                <label for="idkotaalamat">Kota Alamat</label>
                <select id="idkotaalamat" name="idkotaalamat">
                    <option value="">-- Pilih Kota Alamat --</option>
                    <?php
                    mysqli_data_seek($data_kota, 0);
                    while ($kota = mysqli_fetch_assoc($data_kota)) {
                    ?>
                        <option value="<?php echo $kota["idkota"]; ?>" <?php if ($pelanggan["idkotaalamat"] == $kota["idkota"]) echo "selected"; ?>>
                            <?php echo htmlspecialchars($kota["namakota"]); ?>
                        </option>
                    <?php } ?>
                </select>
            </div>

            <div class="form-aksi">
                <button type="submit" name="update" class="tombol tombol-edit">Update</button>
                <a href="index.php" class="tombol tombol-batal">Kembali</a>
            </div>
        </form>
    </div>
</body>
</html>
