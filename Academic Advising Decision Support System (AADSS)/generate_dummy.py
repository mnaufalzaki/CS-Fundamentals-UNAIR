"""Data sintetis dari riwayat mata kuliah; ringkasan tidak dibuat secara acak."""
import json
from pathlib import Path
import random
import pandas as pd
from academic import ROOT, RULES, max_credits, semester_summary
from risk import LEVELS, Snapshot, analyze

# 15 Dosen Tetap Asli S1 Sistem Informasi FST UNAIR (sumber: si.fst.unair.ac.id)
SI_LECTURERS_UNAIR = [
    'Dr. Eva Hariyanti, S.Si., M.T.',
    'Drs. Eto Wuryanto, DEA.',
    'Dr. Ir. Dyah Herawatie, M.Si.',
    'Dr. Indah Werdiningsih, S.Si., M.Kom.',
    'Badrus Zaman, S.Kom., M.Cs.',
    'Taufik, S.T., M.Kom.',
    'Ira Puspitasari, S.T., M.T., Ph.D.',
    'Barry Nuqoba, S.Si., M.Kom., Ph.D.',
    'Dr. Rimuljo Hendradi, S.Si., M.Si.',
    'Endah Purwanti, S.Si., M.Kom.',
    'Dr. Indra Kharisma Raharjana, S.Kom., M.T.',
    'Faried Effendy, S.Si., M.Kom.',
    'Purbandini, S.Si., M.Kom.',
    'Army Justitia, S.Kom., M.Kom., Ph.D.',
    'Nania Nuzulita, S.Kom., M.Kom.',
]

NAMES_BASE = [
    'Naufal Pratama', 'Alya Rahma', 'Bima Saputra', 'Dinda Maharani', 'Rafi Aditya',
    'Salsabila Putri', 'Fajar Ramadhan', 'Nadia Azzahra', 'Arga Wijaya', 'Intan Permata',
    'Rizky Maulana', 'Citra Lestari', 'Dimas Arya', 'Zahra Amalia', 'Farhan Akbar',
    'Tiara Anindya', 'Bagas Wicaksono', 'Nabila Safira', 'Kevin Mahendra', 'Putri Larasati',
    'Ilham Fauzan', 'Vina Oktaviani', 'Reza Firmansyah', 'Sinta Dewi', 'Galih Prakoso',
    'Hana Kirana', 'Yoga Pratama', 'Amira Nadhira', 'Aditya Nugraha', 'Dea Febrianti',
]

FIRST_NAMES = [
    'Arief', 'Bella', 'Cahya', 'Danu', 'Eka', 'Faris', 'Gita', 'Hadi', 'Indah', 'Joko',
    'Kartika', 'Lutfi', 'Maya', 'Nanda', 'Oki', 'Pandu', 'Qori', 'Rangga', 'Shania', 'Tegar',
    'Ulfah', 'Vino', 'Winda', 'Yusuf', 'Zaki', 'Anisa', 'Bayu', 'Chandra', 'Dewi', 'Erlangga',
    'Fikri', 'Ghina', 'Haikal', 'Icha', 'Jihan', 'Kamil', 'Laras', 'Miko', 'Nisrina', 'Omar',
]
LAST_NAMES = [
    'Setiawan', 'Kusuma', 'Pradana', 'Wibowo', 'Lestari', 'Hidayat', 'Nugroho', 'Sari',
    'Purnama', 'Santoso', 'Wijaya', 'Permana', 'Utami', 'Hakim', 'Putra', 'Rahmawati',
    'Maulida', 'Firdaus', 'Syahputra', 'Anggraini', 'Prasetyo', 'Kurniawan', 'Ramadhani', 'Azzahra',
]


def _build_si_names(total=120):
    names = list(NAMES_BASE)
    used = set(names)
    idx = 0
    while len(names) < total:
        f = FIRST_NAMES[(idx * 7 + 3) % len(FIRST_NAMES)]
        l = LAST_NAMES[(idx * 5 + idx // len(FIRST_NAMES) * 3 + 1) % len(LAST_NAMES)]
        cand = f'{f} {l}'
        if cand not in used:
            names.append(cand)
            used.add(cand)
        idx += 1
    return names


SI_ADVISOR_TEMPLATES = [
    ['Konsisten', 'IPS menurun', 'Progres tertinggal', 'Konsisten', 'Pemulihan nilai', 'Progres lambat', 'IPK rendah', 'D berlebih'],
    ['Konsisten', 'Konsisten', 'Progres tertinggal', 'IPS menurun', 'Pemulihan nilai', 'Progres lambat', 'D berlebih', 'Konsisten'],
    ['Konsisten', 'IPS menurun', 'IPK rendah', 'Konsisten', 'D berlebih', 'Progres lambat', 'Progres tertinggal', 'Pemulihan nilai'],
    ['Konsisten', 'Konsisten', 'Progres lambat', 'IPS menurun', 'IPK rendah', 'D berlebih', 'Pemulihan nilai', 'Konsisten'],
    ['Konsisten', 'IPS menurun', 'Progres tertinggal', 'Pemulihan nilai', 'Konsisten', 'D berlebih', 'Progres lambat', 'Konsisten'],
]

CONSIDERATIONS = {
    'Konsisten': 'Progres studi sesuai target; KRS disetujui hingga batas maksimum SKS.',
    'IPS menurun': 'IPS menurun bertahap; disarankan pembatasan beban SKS dan evaluasi metode belajar.',
    'Progres tertinggal': 'SKS kumulatif di bawah batas Evaluasi I (40 SKS) dan estimasi > 14 semester; diusulkan evaluasi akademik fakultas.',
    'Pemulihan nilai': 'Sedang memperbaiki mata kuliah bernilai D; pantau kelulusan mata kuliah ulang.',
    'Progres lambat': 'Laju kredit di bawah 18 SKS/semester; perlu perencanaan mata kuliah wajib agar lulus tepat waktu.',
    'IPK rendah': 'IPK di bawah 2,00 pada Evaluasi I; diusulkan surat peringatan tertulis pimpinan fakultas dan pembinaan.',
    'D berlebih': 'Proporsi nilai D melebihi 20% SKS lulus; wajib mengulang mata kuliah bernilai D pada semester berikutnya.',
}

ADVISING_NOTES_BY_PROFILE = {
    'Konsisten': [
        'Adaptasi kuliah sangat baik dan aktif menjadi asisten praktikum tanpa mengganggu nilai kelas. Rencana 24 SKS disetujui penuh; didorong mengikuti seleksi tim Gemastik atau PKM semester ini.',
        'Komunikasi saat perwalian terbuka dan target belajar tertata rapi tanpa nilai D. Sudah mulai merancang topik minat Sistem Enterprise dan berencana mendaftar magang MBKM semester depan.',
        'Progres KHS stabil sejak semester awal meski aktif di organisasi mahasiswa. Konsultasi difokuskan pada pemilihan mata kuliah pilihan yang selaras dengan rencana karier bidang data dan bisnis.',
        'Ritme belajar mandiri sangat baik dan siap mengambil beban penuh sesuai batas SKS. Disarankan mulai berdiskusi dengan dosen kelompok riset untuk persiapan topik skripsi lebih awal.',
    ],
    'IPS menurun': [
        'Terlalu aktif di tiga kepanitiaan fakultas dan himpunan pada semester lalu sehingga waktu istirahat dan belajar berkurang. Mahasiswa sepakat mengurangi kegiatan organisasi dan menurunkan beban 2 SKS agar IPS pulih.',
        'Sempat mengalami kelelahan dan kesulitan membagi waktu antara kuliah pagi dan les privat mengajar untuk uang saku tambahan. Disepakati menyusun jadwal belajar mingguan dan kontrol ulang sebelum masa KPRS.',
        'Kesulitan pada mata kuliah pemrograman lanjutan dan jaringan membuat IPS turun dua semester beruntun. Disarankan bergabung kelompok belajar prodi dan mengambil beban SKS terukur.',
        'Terkendala adaptasi tempat tinggal baru serta perjalanan jauh dari rumah orang tua ke Kampus C sehingga beberapa kali terlambat praktikum. Disepakati penataan jadwal kelas lebih efisien.',
    ],
    'Progres tertinggal': [
        'Ibu mahasiswa sempat dirawat di rumah sakit di kampung halaman selama hampir dua bulan sehingga beberapa kali pulang dan tertinggal praktikum. Disepakati kontrak belajar maksimal 15 SKS untuk mengejar ambang 40 SKS Evaluasi I.',
        'Mahasiswa bekerja paruh waktu shift malam untuk membantu biaya kost dan kuliah sehingga tidak mampu mengambil banyak SKS di semester 2-4. Diarahkan menyusun kontrak belajar 15 SKS serta mengajukan info beasiswa/keringanan UKT.',
        'Sempat menjalani perawatan rawat inap DBD menjelang pekan UAS sehingga beberapa mata kuliah tidak terselesaikan. Wajib konsultasi rutin dua pekan sekali bersama dosen wali dan KPS agar target Evaluasi I tercapai.',
        'Terkendala kondisi ekonomi keluarga di semester 3 yang membuat mahasiswa sempat ragu melanjutkan kuliah penuh. Setelah diskusi bersama keluarga, mahasiswa berkomitmen aktif kembali lewat kontrak belajar 15 SKS terfokus.',
    ],
    'Pemulihan nilai': [
        'Tren belajar membaik signifikan setelah semester lalu sempat terdampak masalah keluarga dan berhasil mengulang dua mata kuliah nilai D. Tetap pantau proporsi SKS D agar turun di bawah 20% sebelum semester 6.',
        'Mahasiswa menunjukkan semangat pemulihan yang konsisten setelah rutin berkonsultasi mengenai metode belajar dan manajemen stres ujian. Disarankan mengombinasikan 1 MK ulang dengan MK wajib semester berjalan.',
        'Kondisi kesehatan dan ritme kuliah kini jauh lebih stabil dibanding semester 2. Komitmen perbaikan nilai terjaga dengan baik, lanjutkan pemantauan nilai praktikum secara berkala.',
    ],
    'Progres lambat': [
        'Semester lalu sempat membantu mengelola usaha kecil keluarga saat masa transisi sehingga hanya mengambil sedikit SKS. Semester ini kondisi rumah sudah stabil dan siap menambah 2-3 SKS terukur.',
        'Mahasiswa masih berhati-hati mengambil banyak SKS karena khawatir kewalahan setelah kesulitan adaptasi di tahun pertama. Disusun peta jalan mata kuliah prasyarat agar tidak tertahan di semester 6-7.',
        'IPK sebenarnya terjaga dengan baik, tetapi sempat menunda beberapa mata kuliah wajib karena kendala biaya buku/perangkat di awal kuliah. Disarankan memanfaatkan fasilitas lab FST dan menambah beban SKS bertahap.',
    ],
    'IPK rendah': [
        'Kesulitan adaptasi dari latar belakang SMA non-eksakta pada mata kuliah algoritma, struktur data, dan matematika dasar membuat tiga MK mendapat nilai D/E. Wajib pembinaan intensif, batas KRS 15 SKS, dan pendampingan asisten lab.',
        'Laptop pribadi rusak sejak pertengahan semester sehingga pengerjaan tugas praktikum dan proyek pemrograman banyak terhambat. Diarahkan memanfaatkan ruang komputer FST, membatasi KRS 15 SKS, dan fokus perbaikan MK dasar.',
        'Ayah mahasiswa sempat sakit cukup lama sehingga konsentrasi belajar terganggu dan beberapa ujian tidak maksimal. Disepakati kontrak belajar maksimal 15 SKS, prioritas mengulang MK nilai D, serta evaluasi progres bulanan.',
        'Mahasiswa sempat mengalami tekanan adaptasi perkuliahan dan menarik diri dari lingkungan kelas sehingga tertinggal materi. Sudah diajak diskusi terbuka, dibatasi 15 SKS, dan didampingi rutin oleh dosen wali.',
    ],
    'D berlebih': [
        'Masih terkendala memahami mata kuliah statistik dan basis data sehingga proporsi SKS bernilai D melewati 20% meski IPK di atas 2,00. Disepakati mengulang dua MK berbobot 3 SKS semester ini sambil ikut kelas asistensi.',
        'Sempat terpecah fokus antara kuliah dan persiapan kerja lepas desain/IT di semester 3 sehingga beberapa MK dasar hanya mendapat nilai D. Disusun jadwal pengulangan MK nilai D bertahap agar tidak menumpuk menjelang skripsi.',
        'Kendala manajemen waktu saat pekan proyek akhir semester lalu membuat tiga MK mendapat nilai D. Mahasiswa berkomitmen memprioritaskan perbaikan dua MK nilai D pada KRS semester ini.',
    ],
}

STATUS_BIMBINGAN_MAP = {
    'Konsisten': ['KRS Disetujui', 'Sudah Konsultasi', 'KRS Disetujui'],
    'IPS menurun': ['Sudah Konsultasi', 'Belum Konsultasi'],
    'Progres tertinggal': ['Belum Konsultasi', 'Sudah Konsultasi'],
    'Pemulihan nilai': ['Sudah Konsultasi', 'KRS Disetujui'],
    'Progres lambat': ['Sudah Konsultasi', 'Belum Konsultasi'],
    'IPK rendah': ['Belum Konsultasi', 'Sudah Konsultasi'],
    'D berlebih': ['Belum Konsultasi', 'Sudah Konsultasi'],
}

FST_STRUCTURE = {
    'fakultas': 'Fakultas Sains dan Teknologi (FST)',
    'universitas': 'Universitas Airlangga',
    'kampus': 'Kampus C UNAIR Mulyorejo, Surabaya 60115',
    'pimpinan': {
        'dekan': {
            'nama': 'Prof. Dr. Miratul Khasanah, M.Si.',
            'nip': '196703041992032001',
            'jabatan': 'Dekan Fakultas Sains dan Teknologi',
            'periode': '2025-2030 (lanjutan 2022-2025)',
            'departemen_asal': 'Departemen Kimia',
        },
        'wakil_dekan': [
            {'jabatan': 'Wakil Dekan I (Bidang Akademik dan Kemahasiswaan)', 'nama': 'Dr. Eridani, M.Si.'},
            {'jabatan': 'Wakil Dekan II (Bidang Sumber Daya dan Keuangan)', 'nama': 'Prof. Dr. Suryani Dyah Astuti, M.Si.'},
            {'jabatan': 'Wakil Dekan III (Bidang Riset, Inovasi, dan Komunitas)', 'nama': 'Prof. Dr. Fatmawati, M.Si.'},
        ],
    },
    'departemen': [
        {
            'nama': 'Departemen Matematika',
            'ketua': 'Dr. Herry Suprajitno, M.Si.',
            'prodi_s1': ['S1 Matematika', 'S1 Statistika', 'S1 Sistem Informasi'],
            'prodi_pascasarjana': ['S2 Matematika'],
        },
        {
            'nama': 'Departemen Fisika',
            'ketua': 'Herri Trilaksana, Ph.D.',
            'prodi_s1': ['S1 Fisika', 'S1 Teknik Biomedis'],
            'prodi_pascasarjana': ['S2 Teknik Biomedis'],
        },
        {
            'nama': 'Departemen Kimia',
            'ketua': 'Moh. Zakki Fahmi, Ph.D.',
            'prodi_s1': ['S1 Kimia'],
            'prodi_pascasarjana': ['S2 Kimia'],
        },
        {
            'nama': 'Departemen Biologi',
            'ketua': 'Prof. Dr. Sri Puji Astuti, M.Si.',
            'prodi_s1': ['S1 Biologi', 'S1 Teknik Lingkungan'],
            'prodi_pascasarjana': ['S2 Biologi'],
        },
    ],
    'prodi_s1': [
        {
            'prodi': 'S1 Sistem Informasi',
            'departemen': 'Departemen Matematika',
            'prefix_nim': '18724',
            'kps': 'Dr. Eva Hariyanti, S.Si., M.T.',
            'dosen_wali': SI_LECTURERS_UNAIR,
            'jumlah_mahasiswa': 120,
            'ada_prioritas': True,
        },
        {
            'prodi': 'S1 Matematika',
            'departemen': 'Departemen Matematika',
            'prefix_nim': '18124',
            'kps': 'Dr. Dian Purnamasari, S.Si., M.Si.',
            'dosen_wali': [
                'Dr. Agung Prabowo, S.Si., M.Si.',
                'Lestari Handayani, S.Si., M.Sc.',
                'Dr. Wahyu Hidayat, S.Si., M.Si.',
            ],
            'jumlah_mahasiswa': 27,
            'ada_prioritas': True,
        },
        {
            'prodi': 'S1 Statistika',
            'departemen': 'Departemen Matematika',
            'prefix_nim': '18824',
            'kps': 'Dr. Eko Tjahjono, S.Si., M.Si.',
            'dosen_wali': [
                'Dr. Nurul Hidayati, S.Si., M.Si.',
                'Bagus Santoso, S.Stat., M.Si.',
                'Dr. Rina Kusumawati, S.Si., M.Sc.',
            ],
            'jumlah_mahasiswa': 30,
            'ada_prioritas': False,
        },
        {
            'prodi': 'S1 Fisika',
            'departemen': 'Departemen Fisika',
            'prefix_nim': '18224',
            'kps': 'Dr. Andi Rahmanto, S.Si., M.Si.',
            'dosen_wali': [
                'Dr. Budi Darmawan, S.Si., M.Si.',
                'Siti Aminah, S.Si., M.Sc.',
                'Dr. Taufik Hidayat, S.Si., M.T.',
            ],
            'jumlah_mahasiswa': 24,
            'ada_prioritas': True,
        },
        {
            'prodi': 'S1 Teknik Biomedis',
            'departemen': 'Departemen Fisika',
            'prefix_nim': '18624',
            'kps': 'Dr. Rr. Retno Widyowati, S.Si., M.T.',
            'dosen_wali': [
                'Dr. Fajar Nugroho, S.T., M.T.',
                'Maya Puspita, S.T., M.Sc.',
                'Dr. Irfan Hakim, S.Si., M.T.',
            ],
            'jumlah_mahasiswa': 27,
            'ada_prioritas': False,
        },
        {
            'prodi': 'S1 Kimia',
            'departemen': 'Departemen Kimia',
            'prefix_nim': '18324',
            'kps': 'Dr. Yanuardi Raharjo, S.Si., M.Sc.',
            'dosen_wali': [
                'Dr. Dewi Kurniawati, S.Si., M.Si.',
                'Hendra Wijaya, S.Si., M.Sc.',
                'Dr. Lukman Hakim, S.Si., M.Si.',
            ],
            'jumlah_mahasiswa': 27,
            'ada_prioritas': True,
        },
        {
            'prodi': 'S1 Biologi',
            'departemen': 'Departemen Biologi',
            'prefix_nim': '18424',
            'kps': 'Dr. Dwi Winarni, S.Si., M.Si.',
            'dosen_wali': [
                'Dr. Rini Puspitasari, S.Si., M.Si.',
                'Ahmad Fauzi, S.Si., M.Sc.',
                'Dr. Kartika Sari, S.Si., M.Si.',
            ],
            'jumlah_mahasiswa': 30,
            'ada_prioritas': False,
        },
        {
            'prodi': 'S1 Teknik Lingkungan',
            'departemen': 'Departemen Biologi',
            'prefix_nim': '18524',
            'kps': 'Dr. Nur Indradewi Oktavitri, S.T., M.T.',
            'dosen_wali': [
                'Dr. Dedi Setiawan, S.T., M.T.',
                'Wulan Dari, S.T., M.Sc.',
                'Dr. Rahmat Hidayat, S.T., M.T.',
            ],
            'jumlah_mahasiswa': 27,
            'ada_prioritas': True,
        },
    ],
    'prodi_s2': ['S2 Biologi', 'S2 Teknik Biomedis', 'S2 Kimia', 'S2 Matematika'],
    'prodi_s3': ['S3 MIPA'],
}

# 14 Fakultas S1 Universitas Airlangga lintas Kampus A, B, dan C (40 Program Studi S1)
UNAIR_STRUCTURE = {
    'universitas': 'Universitas Airlangga',
    'kampus_list': [
        {
            'kampus': 'Kampus A',
            'lokasi': 'Jl. Prof. Dr. Moestopo 47, Surabaya',
            'fokus': 'Ilmu Kedokteran & Kedokteran Gigi',
            'fakultas': [
                {
                    'kode': 'FK',
                    'nama': 'Fakultas Kedokteran',
                    'prodi_s1': [
                        {'prodi': 'S1 Kedokteran', 'mahasiswa': 240, 'dosen_wali': 24, 'ada_prioritas': True},
                        {'prodi': 'S1 Kebidanan', 'mahasiswa': 75, 'dosen_wali': 10, 'ada_prioritas': False},
                    ],
                },
                {
                    'kode': 'FKG',
                    'nama': 'Fakultas Kedokteran Gigi',
                    'prodi_s1': [
                        {'prodi': 'S1 Kedokteran Gigi', 'mahasiswa': 165, 'dosen_wali': 18, 'ada_prioritas': True},
                    ],
                },
            ],
        },
        {
            'kampus': 'Kampus B',
            'lokasi': 'Jl. Airlangga 4-6 / Dharmawangsa, Surabaya',
            'fokus': 'Ilmu Hukum, Ekonomi, Sosial, Politik, Budaya & Psikologi',
            'fakultas': [
                {
                    'kode': 'FH',
                    'nama': 'Fakultas Hukum',
                    'prodi_s1': [
                        {'prodi': 'S1 Ilmu Hukum', 'mahasiswa': 280, 'dosen_wali': 26, 'ada_prioritas': True},
                    ],
                },
                {
                    'kode': 'FEB',
                    'nama': 'Fakultas Ekonomi dan Bisnis',
                    'prodi_s1': [
                        {'prodi': 'S1 Akuntansi', 'mahasiswa': 220, 'dosen_wali': 20, 'ada_prioritas': True},
                        {'prodi': 'S1 Manajemen', 'mahasiswa': 240, 'dosen_wali': 22, 'ada_prioritas': True},
                        {'prodi': 'S1 Ekonomi Pembangunan', 'mahasiswa': 140, 'dosen_wali': 14, 'ada_prioritas': True},
                        {'prodi': 'S1 Ekonomi Islam', 'mahasiswa': 150, 'dosen_wali': 15, 'ada_prioritas': False},
                    ],
                },
                {
                    'kode': 'FISIP',
                    'nama': 'Fakultas Ilmu Sosial dan Ilmu Politik',
                    'prodi_s1': [
                        {'prodi': 'S1 Sosiologi', 'mahasiswa': 110, 'dosen_wali': 11, 'ada_prioritas': False},
                        {'prodi': 'S1 Ilmu Komunikasi', 'mahasiswa': 160, 'dosen_wali': 15, 'ada_prioritas': True},
                        {'prodi': 'S1 Hubungan Internasional', 'mahasiswa': 145, 'dosen_wali': 14, 'ada_prioritas': True},
                        {'prodi': 'S1 Administrasi Publik', 'mahasiswa': 125, 'dosen_wali': 12, 'ada_prioritas': False},
                        {'prodi': 'S1 Antropologi', 'mahasiswa': 90, 'dosen_wali': 10, 'ada_prioritas': False},
                        {'prodi': 'S1 Ilmu Informasi dan Perpustakaan', 'mahasiswa': 105, 'dosen_wali': 11, 'ada_prioritas': True},
                        {'prodi': 'S1 Ilmu Politik', 'mahasiswa': 115, 'dosen_wali': 12, 'ada_prioritas': True},
                    ],
                },
                {
                    'kode': 'FIB',
                    'nama': 'Fakultas Ilmu Budaya',
                    'prodi_s1': [
                        {'prodi': 'S1 Ilmu Sejarah', 'mahasiswa': 80, 'dosen_wali': 9, 'ada_prioritas': False},
                        {'prodi': 'S1 Studi Kejepangan', 'mahasiswa': 95, 'dosen_wali': 10, 'ada_prioritas': True},
                        {'prodi': 'S1 Bahasa dan Sastra Indonesia', 'mahasiswa': 105, 'dosen_wali': 11, 'ada_prioritas': False},
                        {'prodi': 'S1 Bahasa dan Sastra Inggris', 'mahasiswa': 135, 'dosen_wali': 14, 'ada_prioritas': True},
                    ],
                },
                {
                    'kode': 'FPsi',
                    'nama': 'Fakultas Psikologi',
                    'prodi_s1': [
                        {'prodi': 'S1 Psikologi', 'mahasiswa': 210, 'dosen_wali': 20, 'ada_prioritas': True},
                    ],
                },
            ],
        },
        {
            'kampus': 'Kampus C',
            'lokasi': 'Mulyorejo / MERR, Surabaya Timur',
            'fokus': 'Sains, Teknologi, Multidisiplin & Kesehatan Murni',
            'fakultas': [
                {
                    'kode': 'FST',
                    'nama': 'Fakultas Sains dan Teknologi',
                    'sumber_sinkron': 'mahasiswa_fst.csv',
                    'prodi_s1': [
                        {'prodi': p['prodi'], 'mahasiswa': p['jumlah_mahasiswa'], 'dosen_wali': len(p['dosen_wali']), 'ada_prioritas': p['ada_prioritas']}
                        for p in FST_STRUCTURE['prodi_s1']
                    ],
                },
                {
                    'kode': 'FF',
                    'nama': 'Fakultas Farmasi',
                    'prodi_s1': [
                        {'prodi': 'S1 Farmasi', 'mahasiswa': 210, 'dosen_wali': 20, 'ada_prioritas': True},
                    ],
                },
                {
                    'kode': 'FKH',
                    'nama': 'Fakultas Kedokteran Hewan',
                    'prodi_s1': [
                        {'prodi': 'S1 Kedokteran Hewan', 'mahasiswa': 185, 'dosen_wali': 18, 'ada_prioritas': True},
                    ],
                },
                {
                    'kode': 'FKM',
                    'nama': 'Fakultas Kesehatan Masyarakat',
                    'prodi_s1': [
                        {'prodi': 'S1 Kesehatan Masyarakat', 'mahasiswa': 200, 'dosen_wali': 19, 'ada_prioritas': True},
                        {'prodi': 'S1 Gizi', 'mahasiswa': 110, 'dosen_wali': 11, 'ada_prioritas': False},
                    ],
                },
                {
                    'kode': 'FKp',
                    'nama': 'Fakultas Keperawatan',
                    'prodi_s1': [
                        {'prodi': 'S1 Keperawatan', 'mahasiswa': 180, 'dosen_wali': 17, 'ada_prioritas': True},
                    ],
                },
                {
                    'kode': 'FPK',
                    'nama': 'Fakultas Perikanan dan Kelautan',
                    'prodi_s1': [
                        {'prodi': 'S1 Akuakultur', 'mahasiswa': 115, 'dosen_wali': 12, 'ada_prioritas': True},
                        {'prodi': 'S1 Teknologi Hasil Perikanan', 'mahasiswa': 105, 'dosen_wali': 11, 'ada_prioritas': False},
                    ],
                },
                {
                    'kode': 'FTMM',
                    'nama': 'Fakultas Teknologi Maju dan Multidisiplin',
                    'prodi_s1': [
                        {'prodi': 'S1 Teknologi Sains Data', 'mahasiswa': 120, 'dosen_wali': 12, 'ada_prioritas': True},
                        {'prodi': 'S1 Rekayasa Nanoteknologi', 'mahasiswa': 80, 'dosen_wali': 9, 'ada_prioritas': False},
                        {'prodi': 'S1 Teknik Robotika dan Kecerdasan Buatan', 'mahasiswa': 95, 'dosen_wali': 10, 'ada_prioritas': True},
                        {'prodi': 'S1 Teknik Industri', 'mahasiswa': 110, 'dosen_wali': 11, 'ada_prioritas': True},
                        {'prodi': 'S1 Teknik Elektro', 'mahasiswa': 95, 'dosen_wali': 10, 'ada_prioritas': True},
                    ],
                },
            ],
        },
    ],
}


def _simulate_student_semesters(rng, nim, profile, candidates):
    records, summaries = [], []
    budgets = {
        'Konsisten': [20, 20, 19, 24],
        'IPS menurun': [20, 20, 19, 18],
        'Progres tertinggal': [20, 6, 6, 5],
        'Pemulihan nilai': [20, 15, 18, 24],
        'Progres lambat': [20, 12, 12, 12],
        'IPK rendah': [20, 15, 15, 15],
        'D berlebih': [20, 18, 18, 18],
    }
    for semester in range(1, 5):
        previous = [s for s in summaries if s['nim'] == nim and s['semester'] == semester - 1]
        cap = max_credits(previous[0]['ips']) if previous else 20
        budget = min(budgets[profile][semester - 1], cap)
        historical = pd.DataFrame([r for r in records if r['nim'] == nim])
        chosen = []
        if profile == 'Pemulihan nilai' and semester in (3, 4):
            effective = historical.sort_values('semester').drop_duplicates('kode', keep='last')
            ds = effective[effective.nilai == 'D']
            if not ds.empty:
                c = candidates[candidates.kode == ds.iloc[0]['kode']].iloc[0]
                chosen.append(c)
                budget -= int(c.sks)
        done = set(historical['kode']) if not historical.empty else set()
        available = candidates[(candidates.semester_anjuran <= semester) & ~candidates.kode.isin(done)]
        for _, course in available.iterrows():
            if int(course.sks) <= budget:
                chosen.append(course)
                budget -= int(course.sks)
        for course in chosen:
            if profile == 'Konsisten':
                grade = rng.choice(['A', 'A', 'AB', 'AB', 'B'])
            elif profile == 'IPS menurun':
                options = [['A', 'AB', 'B'], ['AB', 'B', 'BC'], ['BC', 'C', 'C'], ['C', 'D', 'D']]
                grade = rng.choice(options[semester - 1])
            elif profile in ('Progres tertinggal', 'IPK rendah'):
                grade = rng.choice(['C', 'D', 'D'])
            elif profile == 'D berlebih':
                grade = rng.choice(['A', 'AB', 'D', 'D'])
            elif profile == 'Pemulihan nilai':
                grade = rng.choice(['C', 'D', 'D']) if semester <= 2 else rng.choice(['A', 'AB', 'B'])
            else:
                grade = rng.choice(['A', 'AB', 'B', 'BC'])
            records.append(dict(nim=nim, semester=semester, kode=course.kode, nilai=grade))
        grades = pd.DataFrame(records)
        summary = semester_summary(grades, candidates, nim, semester)
        assert summary['sks_diambil'] <= cap
        summaries.append(summary)
    return records, summaries


def generate(seed=2024):
    rng = random.Random(seed)
    catalog = pd.read_csv(ROOT / 'data/kurikulum_2021.csv')
    candidates = catalog[catalog.semester_anjuran <= 4].copy()
    candidates = candidates[~candidates.kode.str.startswith('AG') | (candidates.kode == 'AGI101')]
    si_meta = FST_STRUCTURE['prodi_s1'][0]
    advisors = si_meta['dosen_wali']
    total = si_meta['jumlah_mahasiswa']
    per_advisor = total // len(advisors)
    si_names = _build_si_names(total)

    students, records, summaries = [], [], []
    for index, name in enumerate(si_names):
        nim = f'18724{index + 1:03d}'
        adv_idx = min(index // per_advisor, len(advisors) - 1)
        pos = index - adv_idx * per_advisor
        template = SI_ADVISOR_TEMPLATES[adv_idx % len(SI_ADVISOR_TEMPLATES)]
        profile = template[pos % len(template)]
        advisor = advisors[adv_idx]
        notes_pool = ADVISING_NOTES_BY_PROFILE[profile]
        status_pool = STATUS_BIMBINGAN_MAP[profile]
        students.append(dict(
            nim=nim,
            nama=name,
            angkatan=2024,
            kurikulum=2021,
            skenario=profile,
            departemen=si_meta['departemen'],
            prodi=si_meta['prodi'],
            kps=si_meta['kps'],
            dosen_wali=advisor,
            pertimbangan_dosen_wali=CONSIDERATIONS[profile],
            catatan_perwalian=notes_pool[index % len(notes_pool)],
            status_bimbingan=status_pool[index % len(status_pool)],
        ))
        stu_records, stu_summaries = _simulate_student_semesters(rng, nim, profile, candidates)
        records.extend(stu_records)
        summaries.extend(stu_summaries)
    grades = pd.DataFrame(records)
    grades['berlaku_akhir_semester_4'] = ~grades.duplicated(['nim', 'kode'], keep='last')
    return pd.DataFrame(students), grades, catalog, pd.DataFrame(summaries)


def generate_faculty(seed=2024):
    si_students, _, catalog, si_summaries = generate(seed=seed)
    candidates = catalog[catalog.semester_anjuran <= 4].copy()
    candidates = candidates[~candidates.kode.str.startswith('AG') | (candidates.kode == 'AGI101')]

    all_students = si_students.to_dict('records')
    all_summaries = si_summaries.to_dict('records')

    priority_templates = [
        ['Konsisten', 'Konsisten', 'Konsisten', 'IPS menurun', 'Pemulihan nilai', 'Progres lambat', 'D berlebih', 'Progres tertinggal', 'Konsisten', 'IPK rendah'],
        ['Konsisten', 'Konsisten', 'IPS menurun', 'Pemulihan nilai', 'Progres lambat', 'D berlebih', 'Progres tertinggal', 'IPK rendah', 'Konsisten', 'Progres lambat'],
        ['Konsisten', 'Konsisten', 'Konsisten', 'Konsisten', 'IPS menurun', 'Pemulihan nilai', 'Progres lambat', 'Progres tertinggal', 'D berlebih', 'IPK rendah'],
    ]
    non_priority_templates = [
        ['Konsisten', 'Konsisten', 'Konsisten', 'Konsisten', 'IPS menurun', 'Pemulihan nilai', 'Progres lambat', 'D berlebih', 'Konsisten', 'Progres lambat'],
        ['Konsisten', 'Konsisten', 'Konsisten', 'IPS menurun', 'Pemulihan nilai', 'Progres lambat', 'Konsisten', 'D berlebih', 'Konsisten', 'IPS menurun'],
        ['Konsisten', 'Konsisten', 'Konsisten', 'Konsisten', 'Konsisten', 'Pemulihan nilai', 'Progres lambat', 'IPS menurun', 'D berlebih', 'Konsisten'],
    ]

    for prodi_idx, meta in enumerate(FST_STRUCTURE['prodi_s1'][1:], start=1):
        rng = random.Random(seed + prodi_idx * 101)
        total = meta['jumlah_mahasiswa']
        advisors = meta['dosen_wali']
        per_advisor = total // len(advisors)
        templates = priority_templates if meta.get('ada_prioritas', True) else non_priority_templates
        for index in range(total):
            adv_idx = min(index // per_advisor, len(advisors) - 1)
            pos_in_adv = index - adv_idx * per_advisor
            template = templates[(prodi_idx + adv_idx) % len(templates)]
            profile = template[pos_in_adv % len(template)]
            nim = f"{meta['prefix_nim']}{index + 1:03d}"
            first = FIRST_NAMES[(prodi_idx * 7 + index) % len(FIRST_NAMES)]
            last = LAST_NAMES[(prodi_idx * 5 + index * 3) % len(LAST_NAMES)]
            name = f'{first} {last}'
            notes_pool = ADVISING_NOTES_BY_PROFILE[profile]
            status_pool = STATUS_BIMBINGAN_MAP[profile]
            all_students.append(dict(
                nim=nim,
                nama=name,
                angkatan=2024,
                kurikulum=2021,
                skenario=profile,
                departemen=meta['departemen'],
                prodi=meta['prodi'],
                kps=meta['kps'],
                dosen_wali=advisors[adv_idx],
                pertimbangan_dosen_wali=CONSIDERATIONS[profile],
                catatan_perwalian=notes_pool[(prodi_idx + index) % len(notes_pool)],
                status_bimbingan=status_pool[(prodi_idx + index) % len(status_pool)],
            ))
            _, stu_summaries = _simulate_student_semesters(rng, nim, profile, candidates)
            all_summaries.extend(stu_summaries)

    return pd.DataFrame(all_students), pd.DataFrame(all_summaries), FST_STRUCTURE


def generate_university(students_fst, summaries_fst, seed=2024):
    """Dataset agregat anonim 14 Fakultas S1 UNAIR (Kampus A, B, C; 40 Prodi S1) lintas periode 2-5.
    Angka FST dihitung 100% sinkron langsung dari students_fst dan summaries_fst.
    """
    rng = random.Random(seed + 777)
    fst_counts = {}
    for period in (2, 3, 4, 5):
        sem_df = summaries_fst[summaries_fst.semester == period - 1].set_index('nim')
        for p_meta in FST_STRUCTURE['prodi_s1']:
            p_name = p_meta['prodi']
            p_stu = students_fst[students_fst.prodi == p_name]
            c0 = c1 = c2 = eval_cnt = 0
            for s in p_stu.itertuples():
                row = sem_df.loc[s.nim]
                res = analyze(Snapshot(period, float(row.ips), float(row.ipk), int(row.sks_lulus), int(row.sks_d), max_credits(float(row.ips)), s.nama, s.nim))
                if res['tingkat'] == 0:
                    c0 += 1
                elif res['tingkat'] == 1:
                    c1 += 1
                else:
                    c2 += 1
                if any(a['kode'] in ('EVAL_4', 'EVAL_8', 'MASA', 'MASA_ESTIMASI') for a in res['peringatan']):
                    eval_cnt += 1
            fst_counts[(period, p_name)] = (len(p_stu), c0, c1, c2, eval_cnt)

    rows = []
    for kampus_block in UNAIR_STRUCTURE['kampus_list']:
        kampus = kampus_block['kampus']
        for fak in kampus_block['fakultas']:
            kode_fak = fak['kode']
            nama_fak = fak['nama']
            for p_meta in fak['prodi_s1']:
                p_name = p_meta['prodi']
                total_mhs = p_meta['mahasiswa']
                n_dw = p_meta['dosen_wali']
                has_prio = p_meta['ada_prioritas']
                base_prio_ratio = rng.uniform(0.06, 0.14) if has_prio else 0.0
                base_warn_ratio = rng.uniform(0.28, 0.42)
                for period in (2, 3, 4, 5):
                    if kode_fak == 'FST':
                        mhs, c0, c1, c2, eval_cnt = fst_counts[(period, p_name)]
                    else:
                        # Prioritas evaluasi I muncul nyata mulai awal semester 5 (setelah 4 semester selesai)
                        if period == 5 and has_prio:
                            c2 = max(2, round(total_mhs * base_prio_ratio))
                            eval_cnt = c2
                        elif period == 4 and has_prio:
                            c2 = max(0, round(total_mhs * base_prio_ratio * 0.25))
                            eval_cnt = c2
                        else:
                            c2 = 0
                            eval_cnt = 0
                        warn_scale = {2: 0.72, 3: 0.85, 4: 0.94, 5: 1.0}[period]
                        c1 = max(2, min(total_mhs - c2 - 2, round(total_mhs * base_warn_ratio * warn_scale)))
                        c0 = total_mhs - c1 - c2
                        mhs = total_mhs
                    rows.append({
                        'periode': period,
                        'kampus': kampus,
                        'kode_fakultas': kode_fak,
                        'fakultas': nama_fak,
                        'prodi': p_name,
                        'jumlah_dosen_wali': n_dw,
                        'mahasiswa': mhs,
                        'tanpa_peringatan': c0,
                        'perhatian': c1,
                        'prioritas': c2,
                        'mahasiswa_evaluasi': eval_cnt,
                    })
    return pd.DataFrame(rows), UNAIR_STRUCTURE


def main():
    students, grades, _, summaries = generate()
    for data, name in [(students, 'mahasiswa.csv'), (grades, 'nilai.csv'), (summaries, 'ringkasan_semester.csv')]:
        data.to_csv(ROOT / 'data' / name, index=False)
    students_fst, summaries_fst, structure = generate_faculty()
    students_fst.to_csv(ROOT / 'data' / 'mahasiswa_fst.csv', index=False)
    summaries_fst.to_csv(ROOT / 'data' / 'ringkasan_fst.csv', index=False)
    (ROOT / 'data' / 'struktur_fst.json').write_text(json.dumps(structure, ensure_ascii=False, indent=2), encoding='utf-8')

    univ_df, univ_structure = generate_university(students_fst, summaries_fst)
    univ_df.to_csv(ROOT / 'data' / 'universitas_unair.csv', index=False)
    (ROOT / 'data' / 'struktur_unair.json').write_text(json.dumps(univ_structure, ensure_ascii=False, indent=2), encoding='utf-8')

    notes_path = ROOT / 'data' / 'advising_notes.json'
    if not notes_path.exists():
        notes_path.write_text('{}\n', encoding='utf-8')

    print(
        f'Dibuat {len(students)} mahasiswa SI (15 dosen asli, {len(grades)} nilai, {len(summaries)} ringkasan), '
        f'{len(students_fst)} mahasiswa FST ({len(structure["prodi_s1"])} prodi S1), dan '
        f'{len(univ_df)} baris rekap UNAIR (14 fakultas · 40 prodi S1 · Kampus A/B/C).'
    )


if __name__ == '__main__':
    main()
