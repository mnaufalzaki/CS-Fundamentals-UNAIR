import 'package:flutter/material.dart';
import '../models/jadwal.dart';
import '../services/database_service.dart';
import '../utils/constants.dart';
import '../widgets/jadwal_card.dart';
import '../widgets/empty_state.dart';

/// Halaman Favorit - StatefulWidget (Syarat c)
/// Menampilkan jadwal yang telah difavoritkan dari SQLite (Syarat a)
class FavoritScreen extends StatefulWidget {
  const FavoritScreen({super.key});

  @override
  State<FavoritScreen> createState() => _FavoritScreenState();
}

class _FavoritScreenState extends State<FavoritScreen> {
  final DatabaseService _dbService = DatabaseService.instance;
  List<Jadwal> _favoritList = [];
  bool _isLoading = true;

  @override
  void initState() {
    super.initState();
    _loadFavorit();
  }

  Future<void> _loadFavorit() async {
    setState(() => _isLoading = true);
    final list = await _dbService.getAllFavorit();
    list.sort((a, b) => a.tanggal.compareTo(b.tanggal));
    setState(() {
      _favoritList = list;
      _isLoading = false;
    });
  }

  Future<void> _removeFavorit(Jadwal jadwal) async {
    await _dbService.removeFavorit(jadwal.id);
    await _loadFavorit();
    if (!mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(SnackBar(
      content: const Text(AppStrings.removedFromFavorit),
      behavior: SnackBarBehavior.floating,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(10)),
      duration: const Duration(seconds: 1),
      action: SnackBarAction(
        label: 'Batal',
        onPressed: () async {
          await _dbService.addFavorit(jadwal);
          _loadFavorit();
        },
      ),
    ));
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: AppColors.background,
      appBar: AppBar(
        title: const Text('Jadwal Favorit',
          style: TextStyle(fontWeight: FontWeight.w700, color: Colors.white)),
        backgroundColor: AppColors.primaryDark,
        elevation: 0,
        actions: [
          if (_favoritList.isNotEmpty)
            Padding(
              padding: const EdgeInsets.only(right: 16),
              child: Center(
                child: Container(
                  padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
                  decoration: BoxDecoration(
                    color: Colors.white.withValues(alpha: 0.2),
                    borderRadius: BorderRadius.circular(12),
                  ),
                  child: Text('${_favoritList.length} jadwal',
                    style: const TextStyle(fontSize: 12, fontWeight: FontWeight.w600, color: Colors.white)),
                ),
              ),
            ),
        ],
      ),
      body: _isLoading
        ? const Center(child: CircularProgressIndicator(color: AppColors.primary))
        : _favoritList.isEmpty
          ? const EmptyState(
              icon: Icons.favorite_border,
              title: AppStrings.noFavorit,
              subtitle: 'Tap ikon hati pada jadwal untuk\nmenambahkannya ke favorit',
            )
          : RefreshIndicator(
              onRefresh: _loadFavorit,
              child: ListView.builder(
                padding: const EdgeInsets.only(top: 12, bottom: 100),
                itemCount: _favoritList.length,
                itemBuilder: (context, index) {
                  final jadwal = _favoritList[index];
                  return Dismissible(
                    key: Key('fav-${jadwal.id}'),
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
                    onDismissed: (_) => _removeFavorit(jadwal),
                    child: JadwalCard(
                      jadwal: jadwal,
                      isFavorit: true,
                      onFavoritTap: () => _removeFavorit(jadwal),
                      onTap: () => Navigator.pushNamed(context, '/detail', arguments: jadwal),
                    ),
                  );
                },
              ),
            ),
    );
  }
}
