import 'package:flutter/material.dart';
import '../utils/constants.dart';

/// Widget header untuk menampilkan nama grup (StatelessWidget - Syarat c)
/// Digunakan saat jadwal dikelompokkan berdasarkan tanggal/mata kuliah/ruang
class GroupHeader extends StatelessWidget {
  final String title;
  final int count;
  final IconData icon;
  final Color? color;

  const GroupHeader({
    super.key,
    required this.title,
    required this.count,
    this.icon = Icons.folder_outlined,
    this.color,
  });

  @override
  Widget build(BuildContext context) {
    final headerColor = color ?? AppColors.primary;

    return Container(
      margin: const EdgeInsets.fromLTRB(
        AppSizes.paddingMd,
        AppSizes.paddingMd,
        AppSizes.paddingMd,
        AppSizes.paddingSm,
      ),
      padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
      decoration: BoxDecoration(
        color: headerColor.withValues(alpha: 0.08),
        borderRadius: BorderRadius.circular(AppSizes.radiusSm),
        border: Border.all(
          color: headerColor.withValues(alpha: 0.15),
        ),
      ),
      child: Row(
        children: [
          Icon(icon, size: 18, color: headerColor),
          const SizedBox(width: 8),
          Expanded(
            child: Text(
              title,
              style: TextStyle(
                fontSize: 14,
                fontWeight: FontWeight.w700,
                color: headerColor,
                letterSpacing: -0.2,
              ),
            ),
          ),
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
            decoration: BoxDecoration(
              color: headerColor.withValues(alpha: 0.15),
              borderRadius: BorderRadius.circular(10),
            ),
            child: Text(
              '$count ujian',
              style: TextStyle(
                fontSize: 11,
                fontWeight: FontWeight.w700,
                color: headerColor,
              ),
            ),
          ),
        ],
      ),
    );
  }
}
