function validasiForm() {
    var form = document.forms["formPelanggan"];

    var pelanggan = {
        nama: form["nama"].value.trim(),
        gender: form["gender"].value,
        alamat: form["alamat"].value.trim(),
        idkotalahir: form["idkotalahir"].value,
        tanggal_lahir: form["tanggal_lahir"].value,
        idkotaalamat: form["idkotaalamat"].value
    };

    if (pelanggan.nama == "") {
        alert("Nama tidak boleh kosong");
        form["nama"].focus();
        return false;
    }

    if (pelanggan.gender == "") {
        alert("Gender harus dipilih");
        form["gender"].focus();
        return false;
    }

    if (pelanggan.alamat == "") {
        alert("Alamat tidak boleh kosong");
        form["alamat"].focus();
        return false;
    }

    if (pelanggan.idkotalahir == "") {
        alert("Kota lahir harus dipilih");
        form["idkotalahir"].focus();
        return false;
    }

    if (pelanggan.tanggal_lahir == "") {
        alert("Tanggal lahir harus dipilih");
        form["tanggal_lahir"].focus();
        return false;
    }

    if (pelanggan.idkotaalamat == "") {
        alert("Kota alamat harus dipilih");
        form["idkotaalamat"].focus();
        return false;
    }

    return true;
}
