import 'package:flutter/material.dart';
import '../models/jadwal.dart';
import '../utils/constants.dart';

/// Widget card untuk menampilkan informasi jadwal ujian
/// Ini adalah StatelessWidget - Syarat c
class JadwalCard extends StatelessWidget {
  final Jadwal jadwal;
  final bool isFavorit;
  final VoidCallback? onTap;
  final VoidCallback? onFavoritTap;
  final VoidCallback? onReminderTap;

  const JadwalCard({
    super.key,
    required this.jadwal,
    this.isFavorit = false,
    this.onTap,
    this.onFavoritTap,
    this.onReminderTap,
  });

  @override
  Widget build(BuildContext context) {
    final tipeColor = AppColors.getTipeUjianColor(jadwal.tipeUjian);

    return GestureDetector(
      onTap: onTap,
      child: Container(
        margin: const EdgeInsets.symmetric(
          horizontal: AppSizes.paddingMd,
          vertical: AppSizes.paddingSm / 2,
        ),
        decoration: BoxDecoration(
          color: AppColors.cardBackground,
          borderRadius: BorderRadius.circular(AppSizes.radiusMd),
          border: Border.all(color: AppColors.border, width: 1),
          boxShadow: [
            BoxShadow(
              color: Colors.black.withValues(alpha: 0.04),
              blurRadius: 8,
              offset: const Offset(0, 2),
            ),
          ],
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Colored top bar
            Container(
              height: 4,
              decoration: BoxDecoration(
                color: tipeColor,
                borderRadius: const BorderRadius.only(
                  topLeft: Radius.circular(AppSizes.radiusMd),
                  topRight: Radius.circular(AppSizes.radiusMd),
                ),
              ),
            ),
            Padding(
              padding: const EdgeInsets.all(AppSizes.paddingMd),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  // Header: Mata Kuliah + Tipe Badge
                  Row(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Expanded(
                        child: Text(
                          jadwal.mataKuliah,
                          style: const TextStyle(
                            fontSize: 16,
                            fontWeight: FontWeight.w700,
                            color: AppColors.textPrimary,
                            letterSpacing: -0.3,
                          ),
                        ),
                      ),
                      const SizedBox(width: 8),
                      Container(
                        padding: const EdgeInsets.symmetric(
                          horizontal: 10,
                          vertical: 4,
                        ),
                        decoration: BoxDecoration(
                          color: tipeColor.withValues(alpha: 0.1),
                          borderRadius: BorderRadius.circular(20),
                          border: Border.all(
                            color: tipeColor.withValues(alpha: 0.3),
                          ),
                        ),
                        child: Text(
                          jadwal.tipeUjian,
                          style: TextStyle(
                            fontSize: 11,
                            fontWeight: FontWeight.w700,
                            color: tipeColor,
                            letterSpacing: 0.5,
                          ),
                        ),
                      ),
                    ],
                  ),

                  const SizedBox(height: 4),

                  // Dosen
                  Text(
                    jadwal.dosen,
                    style: const TextStyle(
                      fontSize: 13,
                      color: AppColors.textSecondary,
                      fontWeight: FontWeight.w500,
                    ),
                  ),

                  const SizedBox(height: 12),

                  // Info row: Tanggal, Waktu, Ruang
                  Row(
                    children: [
                      _buildInfoChip(
                        Icons.calendar_today_rounded,
                        _formatTanggal(jadwal.tanggal),
                        AppColors.primary,
                      ),
                      const SizedBox(width: 8),
                      _buildInfoChip(
                        Icons.access_time_rounded,
                        jadwal.waktuFormatted,
                        AppColors.secondary,
                      ),
                    ],
                  ),

                  const SizedBox(height: 8),

                  Row(
                    children: [
                      _buildInfoChip(
                        Icons.location_on_rounded,
                        jadwal.lokasiFormatted,
                        AppColors.accent,
                      ),
                      const Spacer(),
                      // Action buttons
                      if (onReminderTap != null)
                        _buildActionButton(
                          Icons.notifications_outlined,
                          onReminderTap!,
                          AppColors.warning,
                        ),
                      if (onFavoritTap != null) ...[
                        const SizedBox(width: 4),
                        _buildActionButton(
                          isFavorit
                              ? Icons.favorite_rounded
                              : Icons.favorite_border_rounded,
                          onFavoritTap!,
                          isFavorit ? AppColors.error : AppColors.textTertiary,
                        ),
                      ],
                    ],
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildInfoChip(IconData icon, String text, Color color) {
    return Flexible(
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
        decoration: BoxDecoration(
          color: color.withValues(alpha: 0.08),
          borderRadius: BorderRadius.circular(6),
        ),
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(icon, size: 13, color: color),
            const SizedBox(width: 4),
            Flexible(
              child: Text(
                text,
                style: TextStyle(
                  fontSize: 11,
                  fontWeight: FontWeight.w600,
                  color: color,
                ),
                overflow: TextOverflow.ellipsis,
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildActionButton(
      IconData icon, VoidCallback onTap, Color color) {
    return Material(
      color: Colors.transparent,
      child: InkWell(
        onTap: onTap,
        borderRadius: BorderRadius.circular(20),
        child: Padding(
          padding: const EdgeInsets.all(6),
          child: Icon(icon, size: 20, color: color),
        ),
      ),
    );
  }

  String _formatTanggal(String tanggal) {
    final dt = DateTime.parse(tanggal);
    const months = [
      '', 'Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun',
      'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des'
    ];
    const days = ['Sen', 'Sel', 'Rab', 'Kam', 'Jum', 'Sab', 'Min'];
    return '${days[dt.weekday - 1]}, ${dt.day} ${months[dt.month]}';
  }
}
