import 'package:sqflite/sqflite.dart';
// ignore: depend_on_referenced_packages
import 'package:path/path.dart';
import '../models/jadwal.dart';

/// Service untuk penyimpanan data lokal menggunakan SQLite
/// Mengimplementasikan Pengolahan dan Penyimpanan data - Syarat a
class DatabaseService {
  static Database? _database;
  static final DatabaseService instance = DatabaseService._internal();

  DatabaseService._internal();

  /// Mendapatkan instance database (singleton)
  Future<Database> get database async {
    if (_database != null) return _database!;
    _database = await _initDatabase();
    return _database!;
  }

  /// Inisialisasi database SQLite
  Future<Database> _initDatabase() async {
    final String path = join(await getDatabasesPath(), 'jadwal_ujian.db');
    return await openDatabase(
      path,
      version: 1,
      onCreate: _onCreate,
    );
  }

  /// Membuat tabel-tabel yang diperlukan
  Future<void> _onCreate(Database db, int version) async {
    // Tabel favorit untuk menyimpan jadwal yang difavoritkan
    await db.execute('''
      CREATE TABLE favorit (
        id INTEGER PRIMARY KEY,
        mataKuliah TEXT NOT NULL,
        dosen TEXT NOT NULL,
        tanggal TEXT NOT NULL,
        waktuMulai TEXT NOT NULL,
        waktuSelesai TEXT NOT NULL,
        ruang TEXT NOT NULL,
        gedung TEXT NOT NULL,
        tipeUjian TEXT NOT NULL,
        semester TEXT NOT NULL
      )
    ''');

    // Tabel pengingat untuk reminder jadwal ujian
    await db.execute('''
      CREATE TABLE reminders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        jadwalId INTEGER NOT NULL,
        mataKuliah TEXT NOT NULL,
        tanggal TEXT NOT NULL,
        waktuMulai TEXT NOT NULL,
        ruang TEXT NOT NULL,
        catatanReminder TEXT NOT NULL,
        waktuReminder TEXT NOT NULL
      )
    ''');
  }

  // ============================================
  // OPERASI CRUD FAVORIT
  // ============================================

  /// Menambahkan jadwal ke favorit
  Future<int> addFavorit(Jadwal jadwal) async {
    final db = await database;
    return await db.insert(
      'favorit',
      jadwal.toMap(),
      conflictAlgorithm: ConflictAlgorithm.replace,
    );
  }

  /// Menghapus jadwal dari favorit
  Future<int> removeFavorit(int jadwalId) async {
    final db = await database;
    return await db.delete(
      'favorit',
      where: 'id = ?',
      whereArgs: [jadwalId],
    );
  }

  /// Mengambil semua jadwal favorit
  Future<List<Jadwal>> getAllFavorit() async {
    final db = await database;
    final List<Map<String, dynamic>> maps = await db.query('favorit');
    return maps.map((map) {
      return Jadwal(
        id: map['id'],
        mataKuliah: map['mataKuliah'],
        dosen: map['dosen'],
        tanggal: map['tanggal'],
        waktuMulai: map['waktuMulai'],
        waktuSelesai: map['waktuSelesai'],
        ruang: map['ruang'],
        gedung: map['gedung'],
        tipeUjian: map['tipeUjian'],
        semester: map['semester'],
        isFavorit: true,
      );
    }).toList();
  }

  /// Cek apakah jadwal sudah difavoritkan
  Future<bool> isFavorit(int jadwalId) async {
    final db = await database;
    final result = await db.query(
      'favorit',
      where: 'id = ?',
      whereArgs: [jadwalId],
    );
    return result.isNotEmpty;
  }

  /// Toggle status favorit
  Future<bool> toggleFavorit(Jadwal jadwal) async {
    final isFav = await isFavorit(jadwal.id);
    if (isFav) {
      await removeFavorit(jadwal.id);
      return false;
    } else {
      await addFavorit(jadwal);
      return true;
    }
  }

  // ============================================
  // OPERASI CRUD REMINDER / PENGINGAT
  // ============================================

  /// Menambahkan pengingat baru
  Future<int> addReminder(Reminder reminder) async {
    final db = await database;
    final map = reminder.toMap();
    map.remove('id'); // auto increment
    return await db.insert('reminders', map);
  }

  /// Menghapus pengingat
  Future<int> removeReminder(int reminderId) async {
    final db = await database;
    return await db.delete(
      'reminders',
      where: 'id = ?',
      whereArgs: [reminderId],
    );
  }

  /// Mengambil semua pengingat
  Future<List<Reminder>> getAllReminders() async {
    final db = await database;
    final List<Map<String, dynamic>> maps = await db.query(
      'reminders',
      orderBy: 'tanggal ASC, waktuMulai ASC',
    );
    return maps.map((map) => Reminder.fromMap(map)).toList();
  }

  /// Mengambil pengingat berdasarkan jadwal ID
  Future<List<Reminder>> getRemindersByJadwalId(int jadwalId) async {
    final db = await database;
    final List<Map<String, dynamic>> maps = await db.query(
      'reminders',
      where: 'jadwalId = ?',
      whereArgs: [jadwalId],
    );
    return maps.map((map) => Reminder.fromMap(map)).toList();
  }

  /// Cek apakah jadwal sudah punya reminder
  Future<bool> hasReminder(int jadwalId) async {
    final db = await database;
    final result = await db.query(
      'reminders',
      where: 'jadwalId = ?',
      whereArgs: [jadwalId],
    );
    return result.isNotEmpty;
  }

  /// Menutup koneksi database
  Future<void> close() async {
    final db = await database;
    db.close();
  }
}
