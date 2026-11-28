import 'package:flutter/material.dart';

/// Konstanta warna dan tema untuk aplikasi Jadwal Ujian
class AppColors {
  // Primary palette - Academic Blue
  static const Color primary = Color(0xFF1A56DB);
  static const Color primaryLight = Color(0xFF3B82F6);
  static const Color primaryDark = Color(0xFF1E3A8A);

  // Secondary palette
  static const Color secondary = Color(0xFF7C3AED);
  static const Color secondaryLight = Color(0xFFA78BFA);

  // Accent colors
  static const Color accent = Color(0xFF06B6D4);
  static const Color accentLight = Color(0xFF67E8F9);

  // Semantic colors
  static const Color success = Color(0xFF10B981);
  static const Color warning = Color(0xFFF59E0B);
  static const Color error = Color(0xFFEF4444);
  static const Color info = Color(0xFF3B82F6);

  // Background colors
  static const Color background = Color(0xFFF8FAFC);
  static const Color surface = Color(0xFFFFFFFF);
  static const Color surfaceVariant = Color(0xFFF1F5F9);
  static const Color cardBackground = Color(0xFFFFFFFF);

  // Text colors
  static const Color textPrimary = Color(0xFF0F172A);
  static const Color textSecondary = Color(0xFF475569);
  static const Color textTertiary = Color(0xFF94A3B8);
  static const Color textOnPrimary = Color(0xFFFFFFFF);

  // Border
  static const Color border = Color(0xFFE2E8F0);
  static const Color divider = Color(0xFFF1F5F9);

  // Tipe ujian colors
  static const Color uts = Color(0xFF3B82F6);
  static const Color uas = Color(0xFFEF4444);
  static const Color quiz = Color(0xFFF59E0B);
  static const Color tugas = Color(0xFF10B981);

  // Gradient
  static const LinearGradient primaryGradient = LinearGradient(
    colors: [Color(0xFF1A56DB), Color(0xFF7C3AED)],
    begin: Alignment.topLeft,
    end: Alignment.bottomRight,
  );

  static const LinearGradient headerGradient = LinearGradient(
    colors: [Color(0xFF1E3A8A), Color(0xFF1A56DB), Color(0xFF3B82F6)],
    begin: Alignment.topLeft,
    end: Alignment.bottomRight,
  );

  static Color getTipeUjianColor(String tipe) {
    switch (tipe.toUpperCase()) {
      case 'UTS':
        return uts;
      case 'UAS':
        return uas;
      case 'QUIZ':
        return quiz;
      case 'TUGAS':
        return tugas;
      default:
        return primary;
    }
  }
}

class AppSizes {
  static const double paddingSm = 8.0;
  static const double paddingMd = 16.0;
  static const double paddingLg = 24.0;
  static const double paddingXl = 32.0;

  static const double radiusSm = 8.0;
  static const double radiusMd = 12.0;
  static const double radiusLg = 16.0;
  static const double radiusXl = 24.0;

  static const double iconSm = 18.0;
  static const double iconMd = 24.0;
  static const double iconLg = 32.0;
}

class AppStrings {
  static const String appName = 'Jadwal Ujian';
  static const String appTagline = 'Sistem Informasi Jadwal Ujian Akademik';
  static const String semester = 'Semester Genap 2025/2026';

  // Tab titles
  static const String home = 'Beranda';
  static const String jadwal = 'Jadwal';
  static const String favorit = 'Favorit';
  static const String pengingat = 'Pengingat';

  // Grouping
  static const String groupByTanggal = 'Tanggal';
  static const String groupByMataKuliah = 'Mata Kuliah';
  static const String groupByRuang = 'Ruang';

  // Messages
  static const String noData = 'Belum ada data';
  static const String noFavorit = 'Belum ada jadwal favorit';
  static const String noReminder = 'Belum ada pengingat';
  static const String loading = 'Memuat data...';
  static const String errorLoad = 'Gagal memuat data';
  static const String addedToFavorit = 'Ditambahkan ke favorit';
  static const String removedFromFavorit = 'Dihapus dari favorit';
  static const String reminderAdded = 'Pengingat berhasil ditambahkan';
  static const String reminderDeleted = 'Pengingat berhasil dihapus';
}
