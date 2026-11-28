/// Model data Jadwal Ujian
/// Merepresentasikan satu jadwal ujian dari REST API
class Jadwal {
  final int id;
  final String mataKuliah;
  final String dosen;
  final String tanggal;
  final String waktuMulai;
  final String waktuSelesai;
  final String ruang;
  final String gedung;
  final String tipeUjian;
  final String semester;
  bool isFavorit;

  Jadwal({
    required this.id,
    required this.mataKuliah,
    required this.dosen,
    required this.tanggal,
    required this.waktuMulai,
    required this.waktuSelesai,
    required this.ruang,
    required this.gedung,
    required this.tipeUjian,
    required this.semester,
    this.isFavorit = false,
  });

  /// Factory constructor untuk parsing JSON dari REST API
  factory Jadwal.fromJson(Map<String, dynamic> json) {
    return Jadwal(
      id: json['id'] as int,
      mataKuliah: json['mataKuliah'] as String,
      dosen: json['dosen'] as String,
      tanggal: json['tanggal'] as String,
      waktuMulai: json['waktuMulai'] as String,
      waktuSelesai: json['waktuSelesai'] as String,
      ruang: json['ruang'] as String,
      gedung: json['gedung'] as String,
      tipeUjian: json['tipeUjian'] as String,
      semester: json['semester'] as String,
      isFavorit: json['isFavorit'] == 1 || json['isFavorit'] == true,
    );
  }

  /// Konversi ke JSON untuk pengiriman data
  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'mataKuliah': mataKuliah,
      'dosen': dosen,
      'tanggal': tanggal,
      'waktuMulai': waktuMulai,
      'waktuSelesai': waktuSelesai,
      'ruang': ruang,
      'gedung': gedung,
      'tipeUjian': tipeUjian,
      'semester': semester,
      'isFavorit': isFavorit ? 1 : 0,
    };
  }

  /// Konversi ke Map untuk SQLite
  Map<String, dynamic> toMap() {
    return {
      'id': id,
      'mataKuliah': mataKuliah,
      'dosen': dosen,
      'tanggal': tanggal,
      'waktuMulai': waktuMulai,
      'waktuSelesai': waktuSelesai,
      'ruang': ruang,
      'gedung': gedung,
      'tipeUjian': tipeUjian,
      'semester': semester,
    };
  }

  /// DateTime dari tanggal string
  DateTime get tanggalDateTime => DateTime.parse(tanggal);

  /// Format tampilan waktu ujian
  String get waktuFormatted => '$waktuMulai - $waktuSelesai';

  /// Format tampilan lokasi
  String get lokasiFormatted => '$ruang, $gedung';

  @override
  String toString() => 'Jadwal($id: $mataKuliah - $tanggal)';
}

/// Model data Pengingat/Reminder
class Reminder {
  final int? id;
  final int jadwalId;
  final String mataKuliah;
  final String tanggal;
  final String waktuMulai;
  final String ruang;
  final String catatanReminder;
  final String waktuReminder; // waktu pengingat

  Reminder({
    this.id,
    required this.jadwalId,
    required this.mataKuliah,
    required this.tanggal,
    required this.waktuMulai,
    required this.ruang,
    required this.catatanReminder,
    required this.waktuReminder,
  });

  factory Reminder.fromMap(Map<String, dynamic> map) {
    return Reminder(
      id: map['id'] as int?,
      jadwalId: map['jadwalId'] as int,
      mataKuliah: map['mataKuliah'] as String,
      tanggal: map['tanggal'] as String,
      waktuMulai: map['waktuMulai'] as String,
      ruang: map['ruang'] as String,
      catatanReminder: map['catatanReminder'] as String,
      waktuReminder: map['waktuReminder'] as String,
    );
  }

  Map<String, dynamic> toMap() {
    return {
      'id': id,
      'jadwalId': jadwalId,
      'mataKuliah': mataKuliah,
      'tanggal': tanggal,
      'waktuMulai': waktuMulai,
      'ruang': ruang,
      'catatanReminder': catatanReminder,
      'waktuReminder': waktuReminder,
    };
  }
}
