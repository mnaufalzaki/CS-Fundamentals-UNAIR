// Tunggu HTML selesai loading
document.addEventListener('DOMContentLoaded', () => {

  // Logika toggle tombol detail profil
  const toggleBtn = document.getElementById('toggle-detail');
  const detailInfo = document.getElementById('detail-info');

  if (toggleBtn && detailInfo) {
    toggleBtn.addEventListener('click', () => {
      // Tampilkan atau sembunyikan info detail
      const isHidden = detailInfo.classList.toggle('hidden');

      // Update teks tombolnya
      toggleBtn.textContent = isHidden ? 'Lihat Detail' : 'Sembunyikan';
    });
  }

  // Logika validasi dan pengiriman form kontak
  const contactForm = document.getElementById('contact-form');
  const successBanner = document.getElementById('success-banner');

  if (contactForm) {
    contactForm.addEventListener('submit', (event) => {
      // Stop form biar nggak refresh halaman
      event.preventDefault();

      // Ambil data dari input
      const nama = document.getElementById('nama');
      const email = document.getElementById('email');
      const pesan = document.getElementById('pesan');

      // Ambil elemen pesan error
      const namaError = document.getElementById('nama-error');
      const emailError = document.getElementById('email-error');
      const pesanError = document.getElementById('pesan-error');

      // Format validasi email
      const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

      // Hapus status validasi lama
      let isValid = true;
      [namaError, emailError, pesanError].forEach(err => err.classList.remove('visible'));
      successBanner.classList.remove('visible');

      // Cek nama wajib diisi
      if (!nama.value.trim()) {
        namaError.classList.add('visible');
        isValid = false;
      }

      // Cek email wajib diisi dan format bener
      if (!email.value.trim() || !emailRegex.test(email.value)) {
        emailError.classList.add('visible');
        isValid = false;
      }

      // Cek pesan wajib diisi
      if (!pesan.value.trim()) {
        pesanError.classList.add('visible');
        isValid = false;
      }

      // Cek kalau semua sudah oke
      if (isValid) {
        // Munculkan pesan sukses
        successBanner.classList.add('visible');

        // Kosongkan form lagi
        contactForm.reset();

        // Scroll ke pesan sukses biar kelihatan
        successBanner.scrollIntoView({ behavior: 'smooth', block: 'center' });

        // Hilangkan pesan sukses setelah 5 detik
        setTimeout(() => {
          successBanner.classList.remove('visible');
        }, 5000);
      }
    });
  }

});
