import 'package:flutter/material.dart';
import '../models/jadwal.dart';
import '../services/database_service.dart';
import '../utils/constants.dart';
import '../widgets/empty_state.dart';

/// Halaman Pengingat - StatefulWidget (Syarat c)
/// Menampilkan daftar pengingat yang tersimpan di SQLite (Syarat a)
class ReminderScreen extends StatefulWidget {
  const ReminderScreen({super.key});

  @override
  State<ReminderScreen> createState() => _ReminderScreenState();
}

class _ReminderScreenState extends State<ReminderScreen> {
  final DatabaseService _dbService = DatabaseService.instance;
  List<Reminder> _reminders = [];
  bool _isLoading = true;

  @override
  void initState() {
    super.initState();
    _loadReminders();
  }

  Future<void> _loadReminders() async {
    setState(() => _isLoading = true);
    final list = await _dbService.getAllReminders();
    setState(() {
      _reminders = list;
      _isLoading = false;
    });
  }

  Future<void> _deleteReminder(Reminder reminder) async {
    await _dbService.removeReminder(reminder.id!);
    await _loadReminders();
    if (!mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(SnackBar(
      content: const Text(AppStrings.reminderDeleted),
      behavior: SnackBarBehavior.floating,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(10)),
    ));
  }

  String _fmtTgl(String t) {
    final dt = DateTime.parse(t);
    const m = ['','Jan','Feb','Mar','Apr','Mei','Jun','Jul','Agu','Sep','Okt','Nov','Des'];
    const d = ['Sen','Sel','Rab','Kam','Jum','Sab','Min'];
    return '${d[dt.weekday-1]}, ${dt.day} ${m[dt.month]} ${dt.year}';
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: AppColors.background,
      appBar: AppBar(
        title: const Text('Pengingat',
          style: TextStyle(fontWeight: FontWeight.w700, color: Colors.white)),
        backgroundColor: AppColors.primaryDark,
        elevation: 0,
        actions: [
          if (_reminders.isNotEmpty)
            Padding(
              padding: const EdgeInsets.only(right: 16),
              child: Center(
                child: Container(
                  padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
                  decoration: BoxDecoration(
                    color: Colors.white.withValues(alpha: 0.2),
                    borderRadius: BorderRadius.circular(12),
                  ),
                  child: Text('${_reminders.length} pengingat',
                    style: const TextStyle(fontSize: 12, fontWeight: FontWeight.w600, color: Colors.white)),
                ),
              ),
            ),
        ],
      ),
      body: _isLoading
        ? const Center(child: CircularProgressIndicator(color: AppColors.primary))
        : _reminders.isEmpty
          ? const EmptyState(
              icon: Icons.notifications_off_outlined,
              title: AppStrings.noReminder,
              subtitle: 'Tap ikon lonceng pada jadwal\nuntuk menambahkan pengingat',
            )
          : RefreshIndicator(
              onRefresh: _loadReminders,
              child: ListView.builder(
                padding: const EdgeInsets.only(top: 12, bottom: 100),
                itemCount: _reminders.length,
                itemBuilder: (context, index) {
                  final reminder = _reminders[index];
                  return _buildReminderCard(reminder);
                },
              ),
            ),
    );
  }

  Widget _buildReminderCard(Reminder reminder) {
    return Dismissible(
      key: Key('rem-${reminder.id}'),
      direction: DismissDirection.endToStart,
      background: Container(
        alignment: Alignment.centerRight,
        padding: const EdgeInsets.only(right: 24),
        margin: const EdgeInsets.symmetric(horizontal: 16, vertical: 4),
        decoration: BoxDecoration(
          color: AppColors.error.withValues(alpha: 0.1),
          borderRadius: BorderRadius.circular(AppSizes.radiusMd),
        ),
        child: const Icon(Icons.delete_rounded, color: AppColors.error),
      ),
      onDismissed: (_) => _deleteReminder(reminder),
      child: Container(
        margin: const EdgeInsets.symmetric(horizontal: 16, vertical: 4),
        decoration: BoxDecoration(
          color: AppColors.surface,
          borderRadius: BorderRadius.circular(AppSizes.radiusMd),
          border: Border.all(color: AppColors.border),
          boxShadow: [BoxShadow(color: Colors.black.withValues(alpha: 0.03), blurRadius: 6, offset: const Offset(0, 2))],
        ),
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          // Top color bar
          Container(
            height: 4,
            decoration: BoxDecoration(
              color: AppColors.warning,
              borderRadius: const BorderRadius.only(
                topLeft: Radius.circular(AppSizes.radiusMd),
                topRight: Radius.circular(AppSizes.radiusMd),
              ),
            ),
          ),
          Padding(
            padding: const EdgeInsets.all(16),
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Row(children: [
                Container(
                  padding: const EdgeInsets.all(8),
                  decoration: BoxDecoration(
                    color: AppColors.warning.withValues(alpha: 0.1),
                    borderRadius: BorderRadius.circular(8),
                  ),
                  child: const Icon(Icons.notifications_active, size: 20, color: AppColors.warning),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                    Text(reminder.mataKuliah,
                      style: const TextStyle(fontSize: 15, fontWeight: FontWeight.w700, color: AppColors.textPrimary)),
                    const SizedBox(height: 2),
                    Text(reminder.catatanReminder,
                      style: const TextStyle(fontSize: 13, color: AppColors.textSecondary)),
                  ]),
                ),
                IconButton(
                  icon: const Icon(Icons.close, size: 18, color: AppColors.textTertiary),
                  onPressed: () => _deleteReminder(reminder),
                ),
              ]),
              const SizedBox(height: 12),
              Row(children: [
                _infoChip(Icons.calendar_today, _fmtTgl(reminder.tanggal), AppColors.primary),
                const SizedBox(width: 8),
                _infoChip(Icons.access_time, reminder.waktuMulai, AppColors.secondary),
                const SizedBox(width: 8),
                _infoChip(Icons.location_on, reminder.ruang, AppColors.accent),
              ]),
            ]),
          ),
        ]),
      ),
    );
  }

  Widget _infoChip(IconData icon, String text, Color color) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
      decoration: BoxDecoration(
        color: color.withValues(alpha: 0.08),
        borderRadius: BorderRadius.circular(6),
      ),
      child: Row(mainAxisSize: MainAxisSize.min, children: [
        Icon(icon, size: 12, color: color),
        const SizedBox(width: 4),
        Text(text, style: TextStyle(fontSize: 11, fontWeight: FontWeight.w600, color: color)),
      ]),
    );
  }
}
