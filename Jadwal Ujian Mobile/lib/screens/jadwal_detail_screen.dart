import 'package:flutter/material.dart';
import '../models/jadwal.dart';
import '../services/database_service.dart';
import '../utils/constants.dart';

/// Halaman Detail Jadwal - StatelessWidget (Syarat c)
class JadwalDetailScreen extends StatelessWidget {
  final Jadwal jadwal;
  const JadwalDetailScreen({super.key, required this.jadwal});

  @override
  Widget build(BuildContext context) {
    final tipeColor = AppColors.getTipeUjianColor(jadwal.tipeUjian);

    return Scaffold(
      backgroundColor: AppColors.background,
      body: CustomScrollView(
        slivers: [
          SliverAppBar(
            expandedHeight: 180,
            pinned: true,
            backgroundColor: tipeColor,
            leading: IconButton(
              icon: const Icon(Icons.arrow_back_ios, color: Colors.white),
              onPressed: () => Navigator.pop(context),
            ),
            flexibleSpace: FlexibleSpaceBar(
              background: Container(
                decoration: BoxDecoration(
                  gradient: LinearGradient(
                    colors: [tipeColor, tipeColor.withValues(alpha: 0.8)],
                    begin: Alignment.topLeft,
                    end: Alignment.bottomRight,
                  ),
                ),
                child: SafeArea(
                  child: Padding(
                    padding: const EdgeInsets.fromLTRB(56, 10, 24, 0),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      mainAxisAlignment: MainAxisAlignment.center,
                      children: [
                        Container(
                          padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 4),
                          decoration: BoxDecoration(
                            color: Colors.white.withValues(alpha: 0.2),
                            borderRadius: BorderRadius.circular(20),
                          ),
                          child: Text(jadwal.tipeUjian,
                            style: const TextStyle(fontSize: 12, fontWeight: FontWeight.w700, color: Colors.white, letterSpacing: 1)),
                        ),
                        const SizedBox(height: 10),
                        Text(jadwal.mataKuliah,
                          style: const TextStyle(fontSize: 22, fontWeight: FontWeight.w800, color: Colors.white, letterSpacing: -0.5)),
                        const SizedBox(height: 4),
                        Text(jadwal.dosen,
                          style: TextStyle(fontSize: 14, color: Colors.white.withValues(alpha: 0.8), fontWeight: FontWeight.w500)),
                      ],
                    ),
                  ),
                ),
              ),
            ),
          ),
          SliverToBoxAdapter(
            child: Padding(
              padding: const EdgeInsets.all(20),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  _buildInfoSection('Waktu Ujian', [
                    _buildInfoRow(Icons.calendar_today_rounded, 'Tanggal', _fmtTgl(jadwal.tanggal), AppColors.primary),
                    _buildInfoRow(Icons.access_time_rounded, 'Waktu', jadwal.waktuFormatted, AppColors.secondary),
                    _buildInfoRow(Icons.timelapse_rounded, 'Durasi', _calcDuration(jadwal.waktuMulai, jadwal.waktuSelesai), AppColors.accent),
                  ]),
                  const SizedBox(height: 16),
                  _buildInfoSection('Lokasi', [
                    _buildInfoRow(Icons.meeting_room_rounded, 'Ruang', jadwal.ruang, AppColors.primary),
                    _buildInfoRow(Icons.business_rounded, 'Gedung', jadwal.gedung, AppColors.secondary),
                  ]),
                  const SizedBox(height: 16),
                  _buildInfoSection('Informasi Lain', [
                    _buildInfoRow(Icons.school_rounded, 'Semester', jadwal.semester, AppColors.primary),
                    _buildInfoRow(Icons.assignment_rounded, 'Tipe', jadwal.tipeUjian, tipeColor),
                  ]),
                  const SizedBox(height: 24),
                  // Action buttons
                  Row(children: [
                    Expanded(child: _ActionButton(
                      icon: Icons.favorite_border_rounded, label: 'Favorit', color: AppColors.error,
                      jadwal: jadwal, actionType: 'favorit',
                    )),
                    const SizedBox(width: 12),
                    Expanded(child: _ActionButton(
                      icon: Icons.notifications_outlined, label: 'Pengingat', color: AppColors.warning,
                      jadwal: jadwal, actionType: 'reminder',
                    )),
                  ]),
                  const SizedBox(height: 80),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildInfoSection(String title, List<Widget> children) {
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: AppColors.surface,
        borderRadius: BorderRadius.circular(AppSizes.radiusMd),
        border: Border.all(color: AppColors.border),
        boxShadow: [BoxShadow(color: Colors.black.withValues(alpha: 0.03), blurRadius: 8, offset: const Offset(0, 2))],
      ),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Text(title, style: const TextStyle(fontSize: 14, fontWeight: FontWeight.w700, color: AppColors.textPrimary, letterSpacing: -0.2)),
        const SizedBox(height: 12),
        ...children,
      ]),
    );
  }

  Widget _buildInfoRow(IconData icon, String label, String value, Color color) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 10),
      child: Row(children: [
        Container(
          padding: const EdgeInsets.all(8),
          decoration: BoxDecoration(color: color.withValues(alpha: 0.1), borderRadius: BorderRadius.circular(8)),
          child: Icon(icon, size: 18, color: color),
        ),
        const SizedBox(width: 12),
        Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Text(label, style: const TextStyle(fontSize: 11, color: AppColors.textTertiary, fontWeight: FontWeight.w500)),
          Text(value, style: const TextStyle(fontSize: 15, fontWeight: FontWeight.w600, color: AppColors.textPrimary)),
        ]),
      ]),
    );
  }

  String _fmtTgl(String t) {
    final dt = DateTime.parse(t);
    const m = ['','Januari','Februari','Maret','April','Mei','Juni','Juli','Agustus','September','Oktober','November','Desember'];
    const d = ['Senin','Selasa','Rabu','Kamis','Jumat','Sabtu','Minggu'];
    return '${d[dt.weekday-1]}, ${dt.day} ${m[dt.month]} ${dt.year}';
  }

  String _calcDuration(String start, String end) {
    final s = start.split(':');
    final e = end.split(':');
    final startMin = int.parse(s[0]) * 60 + int.parse(s[1]);
    final endMin = int.parse(e[0]) * 60 + int.parse(e[1]);
    final diff = endMin - startMin;
    final h = diff ~/ 60;
    final m = diff % 60;
    if (m == 0) return '$h jam';
    return '$h jam $m menit';
  }
}

/// Button aksi di detail - ini StatefulWidget (Syarat c)
class _ActionButton extends StatefulWidget {
  final IconData icon;
  final String label;
  final Color color;
  final Jadwal jadwal;
  final String actionType;

  const _ActionButton({required this.icon, required this.label, required this.color, required this.jadwal, required this.actionType});

  @override
  State<_ActionButton> createState() => _ActionButtonState();
}

class _ActionButtonState extends State<_ActionButton> {
  bool _done = false;

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTap: () async {
        final db = DatabaseService.instance;
        if (widget.actionType == 'favorit') {
          final result = await db.toggleFavorit(widget.jadwal);
          setState(() => _done = result);
          if (!context.mounted) return;
          ScaffoldMessenger.of(context).showSnackBar(SnackBar(
            content: Text(result ? AppStrings.addedToFavorit : AppStrings.removedFromFavorit),
            behavior: SnackBarBehavior.floating, shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(10)),
          ));
        } else {
          await db.addReminder(Reminder(
            jadwalId: widget.jadwal.id, mataKuliah: widget.jadwal.mataKuliah,
            tanggal: widget.jadwal.tanggal, waktuMulai: widget.jadwal.waktuMulai,
            ruang: widget.jadwal.ruang, catatanReminder: 'Ujian ${widget.jadwal.mataKuliah}',
            waktuReminder: DateTime.now().toIso8601String(),
          ));
          setState(() => _done = true);
          if (!context.mounted) return;
          ScaffoldMessenger.of(context).showSnackBar(SnackBar(
            content: const Text(AppStrings.reminderAdded),
            behavior: SnackBarBehavior.floating, shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(10)),
          ));
        }
      },
      child: AnimatedContainer(
        duration: const Duration(milliseconds: 200),
        padding: const EdgeInsets.symmetric(vertical: 14),
        decoration: BoxDecoration(
          color: _done ? widget.color.withValues(alpha: 0.15) : AppColors.surface,
          borderRadius: BorderRadius.circular(AppSizes.radiusMd),
          border: Border.all(color: _done ? widget.color : AppColors.border),
        ),
        child: Row(mainAxisAlignment: MainAxisAlignment.center, children: [
          Icon(_done && widget.actionType == 'favorit' ? Icons.favorite : widget.icon, size: 20, color: widget.color),
          const SizedBox(width: 8),
          Text(_done ? 'Tersimpan' : widget.label,
            style: TextStyle(fontSize: 14, fontWeight: FontWeight.w700, color: widget.color)),
        ]),
      ),
    );
  }
}
