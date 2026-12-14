"""Pengujian otomatis untuk backend FastAPI lokal AADSS v2 (ISIT)."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from starlette.testclient import TestClient
from risk import Snapshot, analyze
from web.server import NOTES_FILE, app


class TestWebAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)
        cls._backup_notes = NOTES_FILE.read_text(encoding='utf-8') if NOTES_FILE.exists() else '{}\n'

    @classmethod
    def tearDownClass(cls):
        NOTES_FILE.write_text(cls._backup_notes, encoding='utf-8')

    def test_health_meta_and_role_menus(self):
        r_health = self.client.get('/api/health')
        self.assertEqual(r_health.status_code, 200)
        body = r_health.json()
        self.assertTrue(body['validation_ok'])
        self.assertEqual(body['students_si'], 120)
        self.assertEqual(body['advisors_si'], 15)
        self.assertEqual(body['students_fst'], 312)
        self.assertEqual(body['faculties_unair'], 14)
        self.assertEqual(body['prodi_unair'], 40)

        r_meta = self.client.get('/api/meta')
        self.assertEqual(r_meta.status_code, 200)
        meta = r_meta.json()
        self.assertEqual(len(meta['roles']), 5)
        self.assertEqual(len(meta['si_advisors']), 15)
        self.assertEqual(meta['si_meta']['kps'], 'Dr. Eva Hariyanti, S.Si., M.T.')
        self.assertIn('Inovasi Sistem Informasi dan Teknologi', meta['course_credit'])

        # Pastikan Cek Individu tidak ada di Dosen Wali & KPS, tapi ada di Mahasiswa
        roles_by_id = {r['id']: [m['id'] for m in r['menus']] for r in meta['roles']}
        self.assertNotIn('cek_individu', roles_by_id['Dosen Wali'])
        self.assertNotIn('cek_individu', roles_by_id['Koordinator Program Studi'])
        self.assertIn('cek_individu', roles_by_id['Mahasiswa'])

    def test_dosen_wali_filtering_and_notes_present(self):
        r = self.client.get('/api/dosen-wali?period=5')
        self.assertEqual(r.status_code, 200)
        data = r.json()
        self.assertEqual(data['advisor'], 'Dr. Eva Hariyanti, S.Si., M.T.')
        self.assertEqual(data['kpis']['total'], 8)
        self.assertGreater(data['kpis']['prioritas'], 0)
        for s in data['students']:
            self.assertTrue(bool(s['catatan_perwalian']))
            self.assertIn(s['status_bimbingan'], ['Belum Konsultasi', 'Sudah Konsultasi', 'KRS Disetujui'])

        r_prio = self.client.get(f"/api/dosen-wali?period=5&advisor={data['advisor']}&status=Prioritas")
        self.assertEqual(r_prio.status_code, 200)
        for s in r_prio.json()['students']:
            self.assertEqual(s['tingkat'], 2)

    def test_student_detail_and_interactive_note_save(self):
        r = self.client.get('/api/student/18724003?period=5&planned_sks=20')
        self.assertEqual(r.status_code, 200)
        body = r.json()
        snap = body['analysis']['input']
        expected = analyze(Snapshot(
            5, snap['ips'], snap['ipk'], snap['sks_lulus'], snap['sks_d'], 20,
            body['student']['nama'], body['student']['nim']
        ))
        self.assertEqual(body['analysis']['tingkat'], expected['tingkat'])
        self.assertGreater(len(body['notes_history']), 0)

        # Simpan catatan perwalian baru & ubah status bimbingan
        save = self.client.post('/api/student/18724003/note', json={
            'note': 'Sudah hadir konsultasi tatap muka; disepakati kontrak 15 SKS fokus perbaikan nilai D.',
            'status_bimbingan': 'Sudah Konsultasi',
            'author': 'Dr. Eva Hariyanti, S.Si., M.T.',
        })
        self.assertEqual(save.status_code, 200)
        saved_body = save.json()
        self.assertTrue(saved_body['saved'])
        self.assertEqual(saved_body['status_bimbingan'], 'Sudah Konsultasi')
        self.assertIn('kontrak 15 SKS', saved_body['catatan_perwalian'])

        # Pastikan tersimpan persisten saat dibaca ulang
        r2 = self.client.get('/api/student/18724003?period=5')
        self.assertEqual(r2.json()['student']['status_bimbingan'], 'Sudah Konsultasi')
        self.assertIn('kontrak 15 SKS', r2.json()['student']['catatan_perwalian'])

    def test_cek_individu_valid_and_invalid(self):
        ok = self.client.post('/api/cek-individu', json={
            'semester_akan': 5, 'ips': 3.2, 'ipk': 3.1,
            'sks_lulus': 76, 'sks_d': 0, 'rencana_sks': 20,
        })
        self.assertEqual(ok.status_code, 200)
        self.assertTrue(ok.json()['valid'])
        self.assertEqual(ok.json()['analysis']['tingkat'], 0)

        bad = self.client.post('/api/cek-individu', json={
            'semester_akan': 5, 'ips': 3.2, 'ipk': 3.1,
            'sks_lulus': 50, 'sks_d': 60, 'rencana_sks': 20,
        })
        self.assertEqual(bad.status_code, 422)
        self.assertFalse(bad.json()['valid'])

    def test_kps_fakultas_and_universitas_kampus_abc(self):
        r_kps = self.client.get('/api/kps?period=5')
        self.assertEqual(r_kps.status_code, 200)
        self.assertEqual(r_kps.json()['kpis']['total'], 120)
        self.assertEqual(len(r_kps.json()['advisor_summary']), 15)

        r_fak = self.client.get('/api/fakultas?period=5')
        self.assertEqual(r_fak.status_code, 200)
        self.assertEqual(r_fak.json()['kpis']['total'], 312)
        self.assertEqual(len(r_fak.json()['prodi_summary']), 8)

        r_uni = self.client.get('/api/universitas?period=5')
        self.assertEqual(r_uni.status_code, 200)
        uni = r_uni.json()
        self.assertTrue(uni['anonymized'])
        self.assertEqual(len(uni['campus_summary']), 3)
        self.assertEqual(len(uni['faculty_table']), 14)
        self.assertEqual(len(uni['prodi_table']), 40)
        self.assertNotIn('students', uni)

        # Pastikan angka FST di Universitas 100% sinkron dengan Akademik Fakultas
        fst_row = next(f for f in uni['faculty_table'] if f['kode_fakultas'] == 'FST')
        self.assertEqual(fst_row['mahasiswa'], r_fak.json()['kpis']['total'])
        self.assertEqual(fst_row['prioritas'], r_fak.json()['kpis']['prioritas'])

        # Filter per Kampus A (2 Fakultas: FK, FKG)
        r_ka = self.client.get('/api/universitas?period=5&campus=Kampus%20A')
        self.assertEqual(r_ka.status_code, 200)
        self.assertEqual(len(r_ka.json()['faculty_table']), 2)

    def test_mahasiswa_portal_and_csv_export(self):
        r_mhs = self.client.get('/api/mahasiswa/18724001?period=5')
        self.assertEqual(r_mhs.status_code, 200)
        self.assertEqual(len(r_mhs.json()['advising_steps']), 3)

        r_csv = self.client.get('/api/export.csv?scope=dosen_wali&period=5')
        self.assertEqual(r_csv.status_code, 200)
        self.assertIn('catatan_perwalian', r_csv.text)

        r_forbidden = self.client.get('/api/data-file/mahasiswa.csv?role=Mahasiswa')
        self.assertEqual(r_forbidden.status_code, 403)


if __name__ == '__main__':
    unittest.main()
