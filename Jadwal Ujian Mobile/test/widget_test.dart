import 'package:flutter_test/flutter_test.dart';
import 'package:jadwal_ujian/main.dart';

void main() {
  testWidgets('App should render', (WidgetTester tester) async {
    await tester.pumpWidget(const JadwalUjianApp());
    expect(find.text('Jadwal Ujian'), findsWidgets);
  });
}
