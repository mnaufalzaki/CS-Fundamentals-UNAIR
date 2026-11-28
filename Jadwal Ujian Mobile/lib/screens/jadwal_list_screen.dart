import 'package:flutter/material.dart';
import '../models/jadwal.dart';
import '../services/api_service.dart';
import '../services/database_service.dart';
import '../utils/constants.dart';
import '../widgets/jadwal_card.dart';
import '../widgets/filter_chip_bar.dart';
import '../widgets/group_header.dart';
import '../widgets/empty_state.dart';

/// Halaman Daftar Jadwal - StatefulWidget (Syarat c)
class JadwalListScreen extends StatefulWidget {
  const JadwalListScreen({super.key});

  @override
  State<JadwalListScreen> createState() => _JadwalListScreenState();
}

class _JadwalListScreenState extends State<JadwalListScreen> {
  final ApiService _apiService = ApiService();
  final DatabaseService _dbService = DatabaseService.instance;

  List<Jadwal> _allJadwal = [];
  Set<int> _favoritIds = {};
  bool _isLoading = true;
  String? _errorMessage;
  int _selectedGroupIndex = 0;
  final List<String> _groupOptions = ['Tanggal', 'Mata Kuliah', 'Ruang'];
  final TextEditingController _searchController = TextEditingController();
  List<Jadwal> _filteredJadwal = [];
  bool _isSearching = false;

  @override
  void initState() {
    super.initState();
    _loadData();
  }

  @override
  void dispose() {
    _searchController.dispose();
    super.dispose();
  }

  Future<void> _loadData() async {
    setState(() { _isLoading = true; _errorMessage = null; });
    try {
      final jadwalList = await _apiService.getSemuaJadwal();
      final favoritList = await _dbService.getAllFavorit();
      jadwalList.sort((a, b) => a.tanggal.compareTo(b.tanggal));
      setState(() {
        _allJadwal = jadwalList;
        _filteredJadwal = jadwalList;
        _favoritIds = favoritList.map((f) => f.id).toSet();
        _isLoading = false;
      });
    } catch (e) {
      setState(() { _errorMessage = 'Gagal memuat data: $e'; _isLoading = false; });
    }
  }

  void _onSearch(String query) {
    setState(() {
      if (query.isEmpty) {
        _filteredJadwal = _allJadwal;
        _isSearching = false;
      } else {
        _isSearching = true;
        final q = query.toLowerCase();
        _filteredJadwal = _allJadwal.where((j) =>
          j.mataKuliah.toLowerCase().contains(q) ||
          j.dosen.toLowerCase().contains(q) ||
          j.ruang.toLowerCase().contains(q)).toList();
      }
    });
  }

  Future<void> _toggleFavorit(Jadwal jadwal) async {
    final isNow = await _dbService.toggleFavorit(jadwal);
    setState(() {
      if (isNow) {
        _favoritIds.add(jadwal.id);
      } else {
        _favoritIds.remove(jadwal.id);
      }
    });
    if (!mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(SnackBar(
      content: Text(isNow ? AppStrings.addedToFavorit : AppStrings.removedFromFavorit),
      behavior: SnackBarBehavior.floating,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(10)),
      duration: const Duration(seconds: 1),
    ));
  }

  Map<String, List<Jadwal>> _groupJadwal() {
    final Map<String, List<Jadwal>> grouped = {};
    for (final j in _filteredJadwal) {
      String key;
      switch (_selectedGroupIndex) {
        case 0: key = j.tanggal; break;
        case 1: key = j.mataKuliah; break;
        case 2: key = '${j.ruang} - ${j.gedung}'; break;
        default: key = j.tanggal;
      }
      grouped.putIfAbsent(key, () => []);
      grouped[key]!.add(j);
    }
    return grouped;
  }

  String _fmtTgl(String t) {
    final dt = DateTime.parse(t);
    const m = ['','Jan','Feb','Mar','Apr','Mei','Jun','Jul','Agu','Sep','Okt','Nov','Des'];
    const d = ['Senin','Selasa','Rabu','Kamis','Jumat','Sabtu','Minggu'];
    return '${d[dt.weekday-1]}, ${dt.day} ${m[dt.month]} ${dt.year}';
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: AppColors.background,
      appBar: AppBar(
        title: const Text('Jadwal Ujian', style: TextStyle(fontWeight: FontWeight.w700, color: Colors.white)),
        backgroundColor: AppColors.primaryDark,
        elevation: 0,
        bottom: PreferredSize(
          preferredSize: const Size.fromHeight(56),
          child: Container(
            padding: const EdgeInsets.fromLTRB(16, 0, 16, 12),
            color: AppColors.primaryDark,
            child: TextField(
              controller: _searchController,
              onChanged: _onSearch,
              style: const TextStyle(color: Colors.white, fontSize: 14),
              decoration: InputDecoration(
                hintText: 'Cari mata kuliah, dosen, ruang...',
                hintStyle: TextStyle(color: Colors.white.withValues(alpha: 0.5), fontSize: 14),
                prefixIcon: Icon(Icons.search, color: Colors.white.withValues(alpha: 0.7), size: 20),
                suffixIcon: _isSearching ? IconButton(
                  icon: Icon(Icons.close, color: Colors.white.withValues(alpha: 0.7), size: 20),
                  onPressed: () { _searchController.clear(); _onSearch(''); },
                ) : null,
                filled: true,
                fillColor: Colors.white.withValues(alpha: 0.15),
                contentPadding: const EdgeInsets.symmetric(vertical: 10),
                border: OutlineInputBorder(borderRadius: BorderRadius.circular(12), borderSide: BorderSide.none),
              ),
            ),
          ),
        ),
      ),
      body: _isLoading
        ? const Center(child: CircularProgressIndicator(color: AppColors.primary))
        : _errorMessage != null
          ? Center(child: Text(_errorMessage!))
          : Column(children: [
              FilterChipBar(filters: _groupOptions, selectedIndex: _selectedGroupIndex,
                onSelected: (i) => setState(() => _selectedGroupIndex = i)),
              if (_isSearching)
                Padding(padding: const EdgeInsets.symmetric(horizontal: 16),
                  child: Text('${_filteredJadwal.length} hasil', style: const TextStyle(fontSize: 12, color: AppColors.textSecondary))),
              Expanded(child: _filteredJadwal.isEmpty
                ? const EmptyState(icon: Icons.search_off, title: 'Tidak Ditemukan', subtitle: 'Coba kata kunci lain')
                : RefreshIndicator(onRefresh: _loadData, child: _buildGroupedList())),
            ]),
    );
  }

  Widget _buildGroupedList() {
    final grouped = _groupJadwal();
    final keys = grouped.keys.toList();
    return ListView.builder(
      padding: const EdgeInsets.only(bottom: 100),
      itemCount: keys.length,
      itemBuilder: (context, gi) {
        final key = keys[gi];
        final items = grouped[key]!;
        final icons = [Icons.calendar_today, Icons.book, Icons.location_on];
        final colors = [AppColors.primary, AppColors.secondary, AppColors.accent];
        final displayKey = _selectedGroupIndex == 0 ? _fmtTgl(key) : key;
        return Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          GroupHeader(title: displayKey, count: items.length, icon: icons[_selectedGroupIndex], color: colors[_selectedGroupIndex]),
          ...items.map((j) => JadwalCard(
            jadwal: j,
            isFavorit: _favoritIds.contains(j.id),
            onFavoritTap: () => _toggleFavorit(j),
            onReminderTap: () => _showAddReminder(j),
            onTap: () => Navigator.pushNamed(context, '/detail', arguments: j),
          )),
        ]);
      },
    );
  }

  void _showAddReminder(Jadwal jadwal) {
    final ctrl = TextEditingController();
    showDialog(context: context, builder: (ctx) => AlertDialog(
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
      title: const Row(children: [
        Icon(Icons.notifications_active, color: AppColors.warning),
        SizedBox(width: 8),
        Text('Tambah Pengingat', style: TextStyle(fontSize: 18, fontWeight: FontWeight.w700)),
      ]),
      content: Column(mainAxisSize: MainAxisSize.min, crossAxisAlignment: CrossAxisAlignment.start, children: [
        Text(jadwal.mataKuliah, style: const TextStyle(fontWeight: FontWeight.w600)),
        Text('${_fmtTgl(jadwal.tanggal)} • ${jadwal.waktuFormatted}', style: const TextStyle(color: AppColors.textSecondary, fontSize: 13)),
        const SizedBox(height: 16),
        TextField(controller: ctrl, maxLines: 3, decoration: InputDecoration(
          hintText: 'Catatan pengingat...', border: OutlineInputBorder(borderRadius: BorderRadius.circular(10)),
          contentPadding: const EdgeInsets.all(12),
        )),
      ]),
      actions: [
        TextButton(onPressed: () => Navigator.pop(ctx), child: const Text('Batal')),
        ElevatedButton(
          onPressed: () async {
            await _dbService.addReminder(Reminder(
              jadwalId: jadwal.id, mataKuliah: jadwal.mataKuliah, tanggal: jadwal.tanggal,
              waktuMulai: jadwal.waktuMulai, ruang: jadwal.ruang,
              catatanReminder: ctrl.text.isEmpty ? 'Ujian ${jadwal.mataKuliah}' : ctrl.text,
              waktuReminder: DateTime.now().toIso8601String(),
            ));
            if (!ctx.mounted) return;
            Navigator.pop(ctx);
            if (!mounted) return;
            ScaffoldMessenger.of(context).showSnackBar(SnackBar(
              content: const Text(AppStrings.reminderAdded), behavior: SnackBarBehavior.floating,
              shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(10)),
            ));
          },
          style: ElevatedButton.styleFrom(backgroundColor: AppColors.primary, foregroundColor: Colors.white,
            shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(10))),
          child: const Text('Simpan'),
        ),
      ],
    ));
  }
}
