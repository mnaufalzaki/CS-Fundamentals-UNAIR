import 'dart:convert';
import 'package:http/http.dart' as http;
import '../models/jadwal.dart';

/// Service untuk mengakses REST API Jadwal Ujian
/// Mengimplementasikan akses data eksternal (REST API) - Syarat b
///
/// Menggunakan mock API server yang berjalan di localhost
/// Jika server tidak tersedia, fallback ke mock data built-in
class ApiService {
  // Base URL untuk REST API server
  // Gunakan 10.0.2.2 untuk Android emulator, localhost untuk iOS/desktop
  static const String _baseUrl = 'http://10.0.2.2:8080';
  static const String _baseUrlIOS = 'http://localhost:8080';

  final http.Client _client;
  bool _useLocalFallback = false;

  ApiService({http.Client? client}) : _client = client ?? http.Client();

  /// GET /api/jadwal - Mengambil semua jadwal ujian dari REST API
  Future<List<Jadwal>> getSemuaJadwal() async {
    // Coba akses REST API terlebih dahulu
    if (!_useLocalFallback) {
      try {
        final response = await _client
            .get(Uri.parse('$_baseUrl/api/jadwal'))
            .timeout(const Duration(seconds: 5));

        if (response.statusCode == 200) {
          final List<dynamic> jsonList = json.decode(response.body);
          return jsonList.map((json) => Jadwal.fromJson(json)).toList();
        }
      } catch (e) {
        // Coba iOS URL
        try {
          final response = await _client
              .get(Uri.parse('$_baseUrlIOS/api/jadwal'))
              .timeout(const Duration(seconds: 3));

          if (response.statusCode == 200) {
            final List<dynamic> jsonList = json.decode(response.body);
            return jsonList.map((json) => Jadwal.fromJson(json)).toList();
          }
        } catch (_) {
          // Fallback ke mock data
          _useLocalFallback = true;
        }
      }
    }

    // Fallback: gunakan mock data (simulasi REST API response)
    return _getMockData();
  }

  /// GET /api/jadwal/:id - Mengambil detail jadwal berdasarkan ID
  Future<Jadwal?> getJadwalById(int id) async {
    if (!_useLocalFallback) {
      try {
        final response = await _client
            .get(Uri.parse('$_baseUrl/api/jadwal/$id'))
            .timeout(const Duration(seconds: 5));

        if (response.statusCode == 200) {
          return Jadwal.fromJson(json.decode(response.body));
        }
      } catch (_) {
        _useLocalFallback = true;
      }
    }

    // Fallback
    final allData = await _getMockData();
    try {
      return allData.firstWhere((j) => j.id == id);
    } catch (_) {
      return null;
    }
  }

  /// GET /api/jadwal?tanggal=... - Filter jadwal berdasarkan tanggal
  Future<List<Jadwal>> getJadwalByTanggal(String tanggal) async {
    final allJadwal = await getSemuaJadwal();
    return allJadwal.where((j) => j.tanggal == tanggal).toList();
  }

  /// GET /api/jadwal?matakuliah=... - Filter berdasarkan mata kuliah
  Future<List<Jadwal>> getJadwalByMataKuliah(String mataKuliah) async {
    final allJadwal = await getSemuaJadwal();
    return allJadwal
        .where((j) => j.mataKuliah.toLowerCase().contains(mataKuliah.toLowerCase()))
        .toList();
  }

  /// GET /api/jadwal?ruang=... - Filter berdasarkan ruang
  Future<List<Jadwal>> getJadwalByRuang(String ruang) async {
    final allJadwal = await getSemuaJadwal();
    return allJadwal
        .where((j) => j.ruang.toLowerCase().contains(ruang.toLowerCase()))
        .toList();
  }

  /// Pencarian jadwal berdasarkan keyword
  Future<List<Jadwal>> searchJadwal(String keyword) async {
    final allJadwal = await getSemuaJadwal();
    final lowerKeyword = keyword.toLowerCase();
    return allJadwal.where((j) {
      return j.mataKuliah.toLowerCase().contains(lowerKeyword) ||
          j.dosen.toLowerCase().contains(lowerKeyword) ||
          j.ruang.toLowerCase().contains(lowerKeyword) ||
          j.gedung.toLowerCase().contains(lowerKeyword) ||
          j.tipeUjian.toLowerCase().contains(lowerKeyword);
    }).toList();
  }

  /// Mock data yang mensimulasikan response dari REST API sistem akademik
  /// Data ini merepresentasikan jadwal ujian semester Genap 2025/2026
  Future<List<Jadwal>> _getMockData() async {
    // Simulasi network delay seperti REST API sesungguhnya
    await Future.delayed(const Duration(milliseconds: 800));

    final String mockJsonResponse = json.encode(_mockJadwalData);
    final List<dynamic> jsonList = json.decode(mockJsonResponse);
    return jsonList.map((j) => Jadwal.fromJson(j)).toList();
  }

  /// Data JSON mock yang merepresentasikan response dari REST API
  /// Mata kuliah S1 Sistem Informasi UNAIR - Semester Genap 2025/2026
  static final List<Map<String, dynamic>> _mockJadwalData = [
    // === SENIN, 1 Juni 2026 (3 matkul) ===
    {
      "id": 1,
      "mataKuliah": "Bahasa Inggris II",
      "dosen": "Dr. Rina Wahyuni, M.Hum.",
      "tanggal": "2026-06-01",
      "waktuMulai": "08:00",
      "waktuSelesai": "09:40",
      "ruang": "SI-101",
      "gedung": "Gedung Sistem Informasi",
      "tipeUjian": "UAS",
      "semester": "Genap 2025/2026"
    },
    {
      "id": 2,
      "mataKuliah": "Pembelajaran Mesin",
      "dosen": "Dr. Faizal Johan Atletiko, S.Kom., M.T.",
      "tanggal": "2026-06-01",
      "waktuMulai": "10:00",
      "waktuSelesai": "12:00",
      "ruang": "SI-201",
      "gedung": "Gedung Sistem Informasi",
      "tipeUjian": "UAS",
      "semester": "Genap 2025/2026"
    },
    {
      "id": 3,
      "mataKuliah": "Pembelajaran Mesin (Praktikum)",
      "dosen": "Dr. Faizal Johan Atletiko, S.Kom., M.T.",
      "tanggal": "2026-06-01",
      "waktuMulai": "13:00",
      "waktuSelesai": "14:40",
      "ruang": "Lab Komputer 1",
      "gedung": "Gedung Sistem Informasi",
      "tipeUjian": "UAS",
      "semester": "Genap 2025/2026"
    },
    // === SELASA, 2 Juni 2026 (2 matkul) ===
    {
      "id": 4,
      "mataKuliah": "Analisis dan Perancangan Sistem Informasi",
      "dosen": "Dr. Bambang Setiawan, S.Kom., M.Kom.",
      "tanggal": "2026-06-02",
      "waktuMulai": "08:00",
      "waktuSelesai": "10:00",
      "ruang": "SI-301",
      "gedung": "Gedung Sistem Informasi",
      "tipeUjian": "UAS",
      "semester": "Genap 2025/2026"
    },
    {
      "id": 5,
      "mataKuliah": "Analisis dan Perancangan Sistem Informasi (Praktikum)",
      "dosen": "Dr. Bambang Setiawan, S.Kom., M.Kom.",
      "tanggal": "2026-06-02",
      "waktuMulai": "10:30",
      "waktuSelesai": "12:30",
      "ruang": "Lab Komputer 2",
      "gedung": "Gedung Sistem Informasi",
      "tipeUjian": "UAS",
      "semester": "Genap 2025/2026"
    },
    // === RABU, 3 Juni 2026 (3 matkul) ===
    {
      "id": 6,
      "mataKuliah": "Jaringan Komputer",
      "dosen": "Dr. Eko Prasetyo, S.Kom., M.Eng.",
      "tanggal": "2026-06-03",
      "waktuMulai": "08:00",
      "waktuSelesai": "10:00",
      "ruang": "SI-201",
      "gedung": "Gedung Sistem Informasi",
      "tipeUjian": "UAS",
      "semester": "Genap 2025/2026"
    },
    {
      "id": 7,
      "mataKuliah": "Jaringan Komputer (Praktikum)",
      "dosen": "Dr. Eko Prasetyo, S.Kom., M.Eng.",
      "tanggal": "2026-06-03",
      "waktuMulai": "10:30",
      "waktuSelesai": "12:30",
      "ruang": "Lab Jaringan",
      "gedung": "Gedung Sistem Informasi",
      "tipeUjian": "UAS",
      "semester": "Genap 2025/2026"
    },
    {
      "id": 8,
      "mataKuliah": "Sistem Enterprise",
      "dosen": "Prof. Ahmad Saikhu, S.Si., M.T.",
      "tanggal": "2026-06-03",
      "waktuMulai": "13:00",
      "waktuSelesai": "15:00",
      "ruang": "SI-301",
      "gedung": "Gedung Sistem Informasi",
      "tipeUjian": "UAS",
      "semester": "Genap 2025/2026"
    },
    // === KAMIS, 4 Juni 2026 (3 matkul) ===
    {
      "id": 9,
      "mataKuliah": "Pemrograman Web",
      "dosen": "Dr. Budi Santoso, S.Kom., M.T.",
      "tanggal": "2026-06-04",
      "waktuMulai": "08:00",
      "waktuSelesai": "10:00",
      "ruang": "SI-101",
      "gedung": "Gedung Sistem Informasi",
      "tipeUjian": "UAS",
      "semester": "Genap 2025/2026"
    },
    {
      "id": 10,
      "mataKuliah": "Pemrograman Web (Praktikum)",
      "dosen": "Dr. Budi Santoso, S.Kom., M.T.",
      "tanggal": "2026-06-04",
      "waktuMulai": "10:30",
      "waktuSelesai": "12:30",
      "ruang": "Lab Komputer 1",
      "gedung": "Gedung Sistem Informasi",
      "tipeUjian": "UAS",
      "semester": "Genap 2025/2026"
    },
    {
      "id": 11,
      "mataKuliah": "Pemrograman Mobile",
      "dosen": "Dr. Rio Ananta, S.Kom., M.Kom.",
      "tanggal": "2026-06-04",
      "waktuMulai": "13:00",
      "waktuSelesai": "15:00",
      "ruang": "SI-201",
      "gedung": "Gedung Sistem Informasi",
      "tipeUjian": "UAS",
      "semester": "Genap 2025/2026"
    },
    // === JUMAT, 5 Juni 2026 (2 matkul) ===
    {
      "id": 12,
      "mataKuliah": "Pemrograman Mobile (Praktikum)",
      "dosen": "Dr. Rio Ananta, S.Kom., M.Kom.",
      "tanggal": "2026-06-05",
      "waktuMulai": "08:00",
      "waktuSelesai": "10:00",
      "ruang": "Lab Komputer 2",
      "gedung": "Gedung Sistem Informasi",
      "tipeUjian": "UAS",
      "semester": "Genap 2025/2026"
    },
    {
      "id": 13,
      "mataKuliah": "Bahasa Inggris II",
      "dosen": "Dr. Rina Wahyuni, M.Hum.",
      "tanggal": "2026-06-05",
      "waktuMulai": "10:30",
      "waktuSelesai": "12:00",
      "ruang": "SI-301",
      "gedung": "Gedung Sistem Informasi",
      "tipeUjian": "UTS",
      "semester": "Genap 2025/2026"
    },
  ];

  void dispose() {
    _client.close();
  }
}
