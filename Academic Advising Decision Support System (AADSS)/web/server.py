"""Backend FastAPI lokal untuk AADSS Universitas Airlangga (Tugas Mata Kuliah ISIT).

Menyediakan API monitoring berjenjang (Mahasiswa, Dosen Wali, KPS 15 Dosen SI,
Akademik Fakultas 8 Prodi S1 FST, Akademik Universitas 14 Fakultas Kampus A/B/C),
catatan/notes perwalian interaktif, dan pedoman ringkas spesifik per peran.
"""
from __future__ import annotations

import csv
import io
import json
import math
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parent.parent
STATIC_DIR = Path(__file__).resolve().parent / 'static'
NOTES_FILE = ROOT / 'data' / 'advising_notes.json'
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from academic import (
    RULES,
    load_data,
    load_faculty_data,
    load_university_data,
    max_credits,
    semester_summary,
    transcript_at,
)
from risk import LEVELS, Snapshot, analyze, validate_snapshot
from validate_data import validate, validate_faculty, validate_university

PERIODS = [2, 3, 4, 5]
SHORT_STATUS = {
    LEVELS[0]: 'Tanpa peringatan',
    LEVELS[1]: 'Perhatian',
    LEVELS[2]: 'Prioritas',
}
VALID_ADVISING_STATUSES = ['Belum Konsultasi', 'Sudah Konsultasi', 'KRS Disetujui']
IDENTIFIED_DATA_ROLES = {'Dosen Wali', 'Koordinator Program Studi', 'Akademik Fakultas'}

ROLE_DEFS = [
    {
        'id': 'Dosen Wali',
        'code': '01',
        'eyebrow': 'PERWALIAN · 8 MAHASISWA WALI',
        'title': 'Dosen Wali',
        'short_desc': 'Pantau mahasiswa bimbingan, catat hasil konsultasi perwalian, dan verifikasi batas SKS KRS.',
        'scope': 'Fokus pada mahasiswa wali bimbingannya: pemantauan status akademik, pencatatan kondisi (notes) perwalian, dan persetujuan KRS.',
        'menus': [
            {'id': 'dashboard', 'code': '01', 'label': 'Dashboard'},
            {'id': 'perwalian', 'code': '02', 'label': 'Perwalian'},
            {'id': 'pedoman', 'code': '03', 'label': 'Pedoman'},
        ],
    },
    {
        'id': 'Koordinator Program Studi',
        'code': '02',
        'eyebrow': 'PRODI SISTEM INFORMASI · 15 DOSEN TETAP',
        'title': 'Koordinator Program Studi',
        'short_desc': 'Pantau sebaran bimbingan 15 dosen tetap Sistem Informasi, status risiko lintas wali, dan tindak lanjut.',
        'scope': 'Monitoring seluruh 15 dosen tetap S1 Sistem Informasi UNAIR (KPS: Dr. Eva Hariyanti, S.Si., M.T.) beserta distribusi status mahasiswa bimbingannya.',
        'menus': [
            {'id': 'kps', 'code': '01', 'label': 'Monitoring Prodi'},
            {'id': 'perwalian', 'code': '02', 'label': 'Perwalian'},
            {'id': 'pedoman', 'code': '03', 'label': 'Pedoman'},
        ],
    },
    {
        'id': 'Akademik Fakultas',
        'code': '03',
        'eyebrow': 'FAKULTAS · 8 PRODI S1 FST',
        'title': 'Akademik Fakultas',
        'short_desc': 'Pantau seluruh 8 Program Studi S1 FST UNAIR dan verifikasi Evaluasi Studi I-III.',
        'scope': 'Monitoring 8 Program Studi S1 Fakultas Sains dan Teknologi (FST) UNAIR beserta verifikasi kasus Evaluasi Studi I-III.',
        'menus': [
            {'id': 'fakultas', 'code': '01', 'label': 'Monitoring FST'},
            {'id': 'pedoman', 'code': '02', 'label': 'Pedoman'},
        ],
    },
    {
        'id': 'Akademik Universitas',
        'code': '04',
        'eyebrow': 'UNAIR · KAMPUS A, B, C (14 FAKULTAS)',
        'title': 'Akademik Universitas',
        'short_desc': 'Monitoring makro 14 Fakultas S1 (40 Prodi S1) lintas Kampus A, B, dan C secara anonim.',
        'scope': 'Monitoring tingkat Universitas Airlangga lintas Kampus A, B, dan C untuk memetakan fakultas dan prodi S1 dengan kasus Prioritas (tanpa identitas mahasiswa).',
        'menus': [
            {'id': 'universitas', 'code': '01', 'label': 'Monitoring UNAIR'},
            {'id': 'pedoman', 'code': '02', 'label': 'Pedoman'},
        ],
    },
    {
        'id': 'Mahasiswa',
        'code': '05',
        'eyebrow': 'PORTAL MAHASISWA · STUDI SAYA',
        'title': 'Mahasiswa',
        'short_desc': 'Lihat batas SKS KRS, status bimbingan, riwayat KHS, dan jalankan simulasi mandiri.',
        'scope': 'Persiapan perwalian mahasiswa: melihat status studi pribadi, langkah perwalian, simulasi rencana KRS, dan riwayat KHS.',
        'menus': [
            {'id': 'mahasiswa', 'code': '01', 'label': 'Studi Saya'},
            {'id': 'cek_individu', 'code': '02', 'label': 'Simulasi KRS'},
            {'id': 'pedoman', 'code': '03', 'label': 'Pedoman'},
        ],
    },
]

ALERT_LABELS = {
    'IPK': 'IPK di bawah 2,00',
    'EVAL_4': 'Evaluasi 4 semester belum terpenuhi',
    'EVAL_8': 'Evaluasi 8 semester belum terpenuhi',
    'D': 'SKS D melebihi 20%',
    'KRS': 'Rencana KRS melebihi batas',
    'PROGRES': 'Estimasi melewati 8 semester',
    'LAJU_NOL': 'Laju SKS nol',
    'MASA': 'Melewati batas studi 14 semester',
    'MASA_ESTIMASI': 'Estimasi melewati 14 semester',
}

EVALUATION_STAGES = {
    'EVAL_4': 'Evaluasi I · 4 semester',
    'EVAL_8': 'Evaluasi II · 8 semester',
    'MASA': 'Evaluasi III · melewati 14 semester',
    'MASA_ESTIMASI': 'Risiko Evaluasi III · estimasi > 14 semester',
}

EVALUATION_MINIMUM = {
    'EVAL_4': '>= 40 SKS dan IPK >= 2,00',
    'EVAL_8': '>= 80 SKS dan IPK >= 2,00',
    'MASA': 'Maksimal 14 semester tanpa cuti',
    'MASA_ESTIMASI': '144 SKS sebelum akhir semester 14',
}

RISK_CRITERIA_GUIDE = [
    {
        'level': 2,
        'status': 'Prioritas konsultasi',
        'singkat': 'Prioritas',
        'kriteria': 'Terpicu jika mahasiswa belum memenuhi Evaluasi I (4 semester: < 40 SKS atau IPK < 2,00), Evaluasi II (8 semester: < 80 SKS atau IPK < 2,00), melewati batas 14 semester, atau estimasi pemenuhan 144 SKS melampaui 14 semester.',
        'tindakan': 'Wajib dijadwalkan konsultasi tatap muka segera, pembatasan beban KRS, penyusunan kontrak perbaikan nilai, dan pelaporan verifikasi evaluasi ke Fakultas.',
        'contoh_notes': 'Ibu mahasiswa sempat dirawat di rumah sakit di kampung halaman sehingga tertinggal praktikum dan SKS lulus baru 37 (< 40 SKS Evaluasi I). Disepakati kontrak belajar 15 SKS fokus perbaikan MK dasar.',
    },
    {
        'level': 1,
        'status': 'Perlu perhatian',
        'singkat': 'Perhatian',
        'kriteria': 'Terpicu jika tidak ada kondisi Evaluasi kritis, namun terdapat minimal satu peringatan: IPK < 2,00 sebelum titik evaluasi, proporsi SKS bernilai D > 20%, rencana KRS melebihi batas IPS, atau estimasi lulus melewati 8 semester.',
        'tindakan': 'Diskusikan strategi belajar, prioritaskan pengulangan mata kuliah bernilai D, dan sesuaikan rencana KRS sebelum approval.',
        'contoh_notes': 'Terlalu aktif di tiga kepanitiaan fakultas semester lalu sehingga IPS menurun dan nilai D mencapai 23%. Mahasiswa sepakat mengurangi organisasi dan mengulang 2 MK nilai D semester ini.',
    },
    {
        'level': 0,
        'status': 'Tidak ada peringatan terdeteksi',
        'singkat': 'Tanpa peringatan',
        'kriteria': 'Seluruh aturan dasar terpenuhi: IPK >= 2,00, SKS lulus sesuai target evaluasi, proporsi nilai D <= 20%, rencana KRS dalam batas IPS, dan estimasi lulus <= 8 semester.',
        'tindakan': 'KRS dapat langsung disetujui sesuai batas SKS. Arahkan mahasiswa pada mata kuliah peminatan, MBKM, atau percepatan persiapan topik skripsi.',
        'contoh_notes': 'Adaptasi kuliah sangat baik (IPK 3,56, 80 SKS tanpa nilai D) dan aktif menjadi asisten praktikum. Rencana 24 SKS disetujui penuh serta didorong mengikuti seleksi Gemastik atau magang MBKM.',
    },
]

ROLE_PEDOMAN_FOCUS = {
    'Dosen Wali': {
        'judul': 'Pedoman Perwalian Dosen Wali',
        'ringkasan': 'Fokus pada pendampingan 8 mahasiswa bimbingan: membaca status risiko, mencatat kondisi mahasiswa pada panel Notes Perwalian, memverifikasi batas SKS KRS, dan mengubah status bimbingan.',
        'tanggung_jawab': [
            'Memprioritaskan konsultasi tatap muka bagi mahasiswa berstatus Prioritas sebelum menyetujui KRS.',
            'Mencatat kondisi akademik dan kesepakatan rencana studi setiap mahasiswa pada Notes Perwalian agar riwayat bimbingan terdokumentasi.',
            'Memastikan rencana total SKS tidak melampaui batas IPS semester sebelumnya dan memantau pengulangan mata kuliah bernilai D.',
        ],
    },
    'Koordinator Program Studi': {
        'judul': 'Pedoman Monitoring Koordinator Program Studi (Sistem Informasi)',
        'ringkasan': 'Fokus pada pemantauan kinerja perwalian lintas 15 dosen tetap S1 Sistem Informasi UNAIR, tren peringatan angkatan, dan tindak lanjut kasus Prioritas sebelum naik ke tingkat Fakultas.',
        'tanggung_jawab': [
            'Memantau distribusi mahasiswa Prioritas, Perhatian, dan Tanpa Peringatan pada setiap dosen wali di program studi.',
            'Mengevaluasi tren jenis peringatan dominan (misalnya estimasi > 8 semester atau proporsi SKS D > 20%) untuk penyesuaian pembinaan prodi.',
            'Menindaklanjuti catatan dosen wali untuk mahasiswa yang masuk kategori Evaluasi I-III sebelum diverifikasi Akademik Fakultas.',
        ],
    },
    'Akademik Fakultas': {
        'judul': 'Pedoman Monitoring Akademik Fakultas (8 Prodi S1 FST)',
        'ringkasan': 'Fokus pada agregasi dan verifikasi Evaluasi Studi I-III di seluruh 8 Program Studi S1 Fakultas Sains dan Teknologi UNAIR serta pemetaan prodi yang memiliki kasus Prioritas.',
        'tanggung_jawab': [
            'Memantau kesehatan akademik seluruh 8 Program Studi S1 FST UNAIR (Departemen Matematika, Fisika, Kimia, dan Biologi).',
            'Memverifikasi daftar mahasiswa yang terkena ambang Evaluasi I (4 sem), Evaluasi II (8 sem), dan Evaluasi III (14 sem).',
            'Meneruskan rekap agregat prodi berstatus Prioritas ke tingkat Akademik Universitas tanpa membuka identitas individu mahasiswa.',
        ],
    },
    'Akademik Universitas': {
        'judul': 'Pedoman Monitoring Akademik Universitas (Kampus A, B, C)',
        'ringkasan': 'Fokus pada pengawasan makro mutu kelulusan tepat waktu lintas 14 Fakultas S1 (40 Program Studi S1) di Kampus A, Kampus B, dan Kampus C Universitas Airlangga secara anonim.',
        'tanggung_jawab': [
            'Memetakan sebaran kasus Prioritas dan Perhatian antar Kampus A, Kampus B, dan Kampus C untuk alokasi intervensi tingkat universitas.',
            'Membandingkan rasio kasus Prioritas antar 14 fakultas S1 guna mendukung kebijakan retensi studi dan target kelulusan tepat waktu.',
            'Menjaga prinsip privasi data: seluruh tampilan universitas bersifat agregat per kampus, fakultas, dan prodi tanpa nama/NIM individu.',
        ],
    },
    'Mahasiswa': {
        'judul': 'Pedoman Persiapan Perwalian Mahasiswa',
        'ringkasan': 'Fokus pada pemahaman batas SKS KRS berdasarkan IPS terakhir, syarat Evaluasi Studi agar tidak terkena peringatan, serta pemanfaatan Simulasi KRS sebelum bertemu dosen wali.',
        'tanggung_jawab': [
            'Memeriksa status studi pribadi, batas SKS KRS, dan syarat evaluasi studi sebelum mengisi KRS di Cyber Campus.',
            'Menggunakan menu Simulasi KRS untuk menguji dampak rencana SKS dan target perbaikan nilai terhadap estimasi lulus 144 SKS.',
            'Menjadwalkan konsultasi dengan dosen wali untuk mendapatkan persetujuan (approval) KRS atau perubahan pada masa KPRS.',
        ],
    },
}


def _clean_val(val: Any) -> Any:
    if val is None:
        return None
    if isinstance(val, float) and (math.isnan(val) or math.isinf(val)):
        return None
    if hasattr(val, 'item'):
        val = val.item()
        if isinstance(val, float) and (math.isnan(val) or math.isinf(val)):
            return None
    return val


def _clean_dict(d: dict[str, Any]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for k, v in d.items():
        if isinstance(v, dict):
            out[k] = _clean_dict(v)
        elif isinstance(v, list):
            out[k] = [_clean_dict(x) if isinstance(x, dict) else _clean_val(x) for x in v]
        else:
            out[k] = _clean_val(v)
    return out


UPSTASH_KEY = 'aadss:advising_notes:v1'
TMP_NOTES_FILE = Path('/tmp/aadss_advising_notes.json')
_NOTES_CACHE: dict[str, Any] | None = None
_NOTES_CACHE_AT: float = 0.0
_NOTES_CACHE_TTL: float = 15.0


def _upstash_creds() -> tuple[str, str] | None:
    url = (os.getenv('KV_REST_API_URL') or os.getenv('UPSTASH_REDIS_REST_URL') or '').strip().rstrip('/')
    token = (os.getenv('KV_REST_API_TOKEN') or os.getenv('UPSTASH_REDIS_REST_TOKEN') or '').strip()
    if url and token:
        return url, token
    return None


def _upstash_cmd(args: list[str]) -> Any:
    creds = _upstash_creds()
    if not creds:
        return None
    url, token = creds
    req = urllib.request.Request(
        url,
        data=json.dumps(args).encode('utf-8'),
        headers={
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json',
        },
        method='POST',
    )
    with urllib.request.urlopen(req, timeout=5) as resp:
        body = json.loads(resp.read().decode('utf-8'))
        return body.get('result')


def _read_notes_store(force_refresh: bool = False) -> dict[str, Any]:
    global _NOTES_CACHE, _NOTES_CACHE_AT
    now = time.monotonic()
    if _upstash_creds():
        if not force_refresh and _NOTES_CACHE is not None and (now - _NOTES_CACHE_AT) < _NOTES_CACHE_TTL:
            return _NOTES_CACHE
        try:
            raw = _upstash_cmd(['GET', UPSTASH_KEY])
            if isinstance(raw, str) and raw:
                data = json.loads(raw)
            elif isinstance(raw, dict):
                data = raw
            else:
                data = {}
            _NOTES_CACHE = data
            _NOTES_CACHE_AT = now
            return data
        except Exception:
            if _NOTES_CACHE is not None:
                return _NOTES_CACHE

    for path in (NOTES_FILE, TMP_NOTES_FILE):
        if path.exists():
            try:
                return json.loads(path.read_text(encoding='utf-8'))
            except json.JSONDecodeError:
                continue
    return {}


def _write_notes_store(payload: dict[str, Any]) -> None:
    global _NOTES_CACHE, _NOTES_CACHE_AT
    serialized = json.dumps(payload, ensure_ascii=False, indent=2) + '\n'
    if _upstash_creds():
        try:
            _upstash_cmd(['SET', UPSTASH_KEY, serialized])
            _NOTES_CACHE = payload
            _NOTES_CACHE_AT = time.monotonic()
            return
        except Exception:
            pass
    try:
        NOTES_FILE.write_text(serialized, encoding='utf-8')
    except OSError:
        TMP_NOTES_FILE.write_text(serialized, encoding='utf-8')
    _NOTES_CACHE = payload
    _NOTES_CACHE_AT = time.monotonic()


class DataStore:
    """Memuat dan memvalidasi dataset AADSS dengan reload otomatis bila file berubah."""

    def __init__(self) -> None:
        self._mtime: tuple[int, ...] | None = None
        self.students: pd.DataFrame = pd.DataFrame()
        self.summaries: pd.DataFrame = pd.DataFrame()
        self.grades: pd.DataFrame = pd.DataFrame()
        self.catalog: pd.DataFrame = pd.DataFrame()
        self.students_fst: pd.DataFrame = pd.DataFrame()
        self.summaries_fst: pd.DataFrame = pd.DataFrame()
        self.fst_structure: dict[str, Any] = {}
        self.univ_df: pd.DataFrame = pd.DataFrame()
        self.univ_structure: dict[str, Any] = {}
        self.validation_ok: bool = False
        self.validation_errors: list[str] = []
        self._cohort_base_cache: dict[int, list[dict[str, Any]]] = {}
        self._faculty_base_cache: dict[int, list[dict[str, Any]]] = {}
        self.refresh()

    def _current_mtime(self) -> tuple[int, ...]:
        files = [
            'mahasiswa.csv', 'ringkasan_semester.csv', 'nilai.csv', 'kurikulum_2021.csv',
            'mahasiswa_fst.csv', 'ringkasan_fst.csv', 'struktur_fst.json',
            'universitas_unair.csv', 'struktur_unair.json',
        ]
        return tuple((ROOT / 'data' / f).stat().st_mtime_ns for f in files)

    def refresh(self) -> None:
        mt = self._current_mtime()
        if mt == self._mtime:
            return
        self.students, self.grades, self.catalog, self.summaries = load_data()
        self.students_fst, self.summaries_fst, self.fst_structure = load_faculty_data()
        self.univ_df, self.univ_structure = load_university_data()
        errs = list(validate(self.students, self.grades, self.catalog, self.summaries))
        errs.extend(validate_faculty(self.students_fst, self.summaries_fst, self.fst_structure))
        errs.extend(validate_university(self.univ_df, self.univ_structure))
        self.validation_ok = len(errs) == 0
        self.validation_errors = errs
        self._cohort_base_cache.clear()
        self._faculty_base_cache.clear()
        self._mtime = mt

    @property
    def si_advisors(self) -> list[str]:
        return list(dict.fromkeys(self.students.dosen_wali.tolist()))

    @property
    def fst_prodi_names(self) -> list[str]:
        return [p['prodi'] for p in self.fst_structure['prodi_s1']]

    @property
    def si_meta(self) -> dict[str, Any]:
        return next(p for p in self.fst_structure['prodi_s1'] if p['prodi'] == 'S1 Sistem Informasi')


store = DataStore()


def _validate_period(period: int) -> int:
    if period not in PERIODS:
        raise HTTPException(status_code=400, detail=f'Periode harus salah satu dari {PERIODS}.')
    return period


def _student_note_overlay(
    nim: str,
    base_note: str,
    base_status: str,
    advisor: str,
    notes_db: dict[str, Any] | None = None,
) -> tuple[str, str, list[dict[str, str]]]:
    if notes_db is None:
        notes_db = _read_notes_store()
    entry = notes_db.get(str(nim), {})
    history: list[dict[str, str]] = [
        {
            'timestamp': 'Awal Semester 5',
            'author': advisor,
            'text': base_note,
            'type': 'initial',
        }
    ]
    extra = entry.get('notes', [])
    for item in extra:
        history.append(item)
    latest_text = extra[-1]['text'] if extra else base_note
    status_bimbingan = entry.get('status_bimbingan') or base_status or 'Belum Konsultasi'
    return latest_text, status_bimbingan, history


def _build_base_cohort(period: int) -> list[dict[str, Any]]:
    store.refresh()
    cached = store._cohort_base_cache.get(period)
    if cached is not None:
        return cached
    sem_summaries = store.summaries[store.summaries.semester == period - 1].set_index('nim')
    rows: list[dict[str, Any]] = []
    for student in store.students.itertuples():
        summary = sem_summaries.loc[student.nim]
        ips = float(summary['ips'])
        ipk = float(summary['ipk'])
        sks_lulus = int(summary['sks_lulus'])
        sks_d = int(summary['sks_d'])
        cap = max_credits(ips)
        result = analyze(Snapshot(period, ips, ipk, sks_lulus, sks_d, cap, student.nama, student.nim))
        base_note = getattr(student, 'catatan_perwalian', student.pertimbangan_dosen_wali)
        base_status = getattr(student, 'status_bimbingan', 'Belum Konsultasi')
        rows.append(_clean_dict({
            'nama': student.nama,
            'nim': str(student.nim),
            'prodi': student.prodi,
            'departemen': student.departemen,
            'dosen_wali': student.dosen_wali,
            'pertimbangan_dosen_wali': student.pertimbangan_dosen_wali,
            'catatan_perwalian': base_note,
            'status_bimbingan': base_status,
            'skenario': getattr(student, 'skenario', ''),
            'ips': ips,
            'ipk': ipk,
            'sks_lulus': sks_lulus,
            'sks_d': sks_d,
            'batas_sks': result['batas_sks'],
            'status': result['kategori'],
            'status_singkat': SHORT_STATUS[result['kategori']],
            'tingkat': result['tingkat'],
            'estimasi_semester': result['estimasi_semester'],
            'alasan': '; '.join(x['judul'] for x in result['peringatan']) or '-',
            'kode_peringatan': [x['kode'] for x in result['peringatan']],
        }))
    rows.sort(key=lambda r: (-r['tingkat'], r['ipk'], r['nama']))
    store._cohort_base_cache[period] = rows
    return rows


def _cohort_rows(period: int, advisor: str | None = None, with_notes: bool = True) -> list[dict[str, Any]]:
    base_rows = _build_base_cohort(period)
    if advisor not in (None, '', 'Semua Dosen Wali'):
        base_rows = [r for r in base_rows if r['dosen_wali'] == advisor]
    if not with_notes:
        return base_rows
    notes_db = _read_notes_store()
    if not notes_db:
        return base_rows
    out: list[dict[str, Any]] = []
    for r in base_rows:
        if r['nim'] in notes_db:
            latest_note, status_bimbingan, _ = _student_note_overlay(
                r['nim'], r['catatan_perwalian'], r['status_bimbingan'], r['dosen_wali'], notes_db=notes_db
            )
            r = {**r, 'catatan_perwalian': latest_note, 'status_bimbingan': status_bimbingan}
        out.append(r)
    return out


def _faculty_rows(period: int, prodi: str | None = None) -> list[dict[str, Any]]:
    store.refresh()
    base_rows = store._faculty_base_cache.get(period)
    if base_rows is None:
        sem_summaries = store.summaries_fst[store.summaries_fst.semester == period - 1].set_index('nim')
        rows: list[dict[str, Any]] = []
        for student in store.students_fst.itertuples():
            summary = sem_summaries.loc[student.nim]
            ips = float(summary['ips'])
            ipk = float(summary['ipk'])
            sks_lulus = int(summary['sks_lulus'])
            sks_d = int(summary['sks_d'])
            cap = max_credits(ips)
            result = analyze(Snapshot(period, ips, ipk, sks_lulus, sks_d, cap, student.nama, student.nim))
            base_note = getattr(student, 'catatan_perwalian', student.pertimbangan_dosen_wali)
            base_status = getattr(student, 'status_bimbingan', 'Belum Konsultasi')
            rows.append(_clean_dict({
                'departemen': student.departemen,
                'prodi': student.prodi,
                'kps': student.kps,
                'dosen_wali': student.dosen_wali,
                'nama': student.nama,
                'nim': str(student.nim),
                'ips': ips,
                'ipk': ipk,
                'sks_lulus': sks_lulus,
                'sks_d': sks_d,
                'batas_sks': result['batas_sks'],
                'status': result['kategori'],
                'status_singkat': SHORT_STATUS[result['kategori']],
                'tingkat': result['tingkat'],
                'estimasi_semester': result['estimasi_semester'],
                'pertimbangan_dosen_wali': student.pertimbangan_dosen_wali,
                'catatan_perwalian': base_note,
                'status_bimbingan': base_status,
                'alasan': '; '.join(x['judul'] for x in result['peringatan']) or '-',
                'kode_peringatan': [x['kode'] for x in result['peringatan']],
            }))
        rows.sort(key=lambda r: (-r['tingkat'], r['ipk'], r['nama']))
        store._faculty_base_cache[period] = rows
        base_rows = rows
    if prodi not in (None, '', 'Semua Program Studi S1 FST (8 Prodi)'):
        return [r for r in base_rows if r['prodi'] == prodi]
    return base_rows


def _count_status(rows: list[dict[str, Any]]) -> dict[str, int]:
    return {
        'total': len(rows),
        'tanpa_peringatan': sum(1 for r in rows if r['tingkat'] == 0),
        'perhatian': sum(1 for r in rows if r['tingkat'] == 1),
        'prioritas': sum(1 for r in rows if r['tingkat'] == 2),
    }


def _filter_rows(
    rows: list[dict[str, Any]],
    status: str | None = None,
    q: str | None = None,
) -> list[dict[str, Any]]:
    filtered = rows
    if status and status not in ('Semua', 'all'):
        s_low = status.strip().lower()
        filtered = [
            r for r in filtered
            if r['status'].lower() == s_low or r['status_singkat'].lower() == s_low
        ]
    if q and q.strip():
        needle = q.strip().lower()
        filtered = [
            r for r in filtered
            if needle in r['nama'].lower()
            or needle in r['nim'].lower()
            or needle in r.get('dosen_wali', '').lower()
            or needle in r.get('prodi', '').lower()
            or needle in r.get('catatan_perwalian', '').lower()
        ]
    return filtered


def _alert_frequency(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    counts: dict[str, int] = {}
    for r in rows:
        for code in r['kode_peringatan']:
            label = ALERT_LABELS.get(code, code)
            counts[label] = counts.get(label, 0) + 1
    return [
        {'peringatan': k, 'mahasiswa': v}
        for k, v in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    ]


def _evaluation_cases(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    cases: list[dict[str, Any]] = []
    for r in rows:
        for code in r['kode_peringatan']:
            if code in EVALUATION_STAGES:
                cases.append({
                    'prodi': r.get('prodi', 'S1 Sistem Informasi'),
                    'nim': r['nim'],
                    'nama': r['nama'],
                    'dosen_wali': r.get('dosen_wali', '-'),
                    'tahap': EVALUATION_STAGES[code],
                    'ketentuan': EVALUATION_MINIMUM[code],
                    'sks_lulus': r['sks_lulus'],
                    'ipk': r['ipk'],
                    'estimasi_semester': r['estimasi_semester'],
                    'catatan_perwalian': r.get('catatan_perwalian', '-'),
                })
    return cases


class CekIndividuPayload(BaseModel):
    semester_akan: int
    ips: float | None = None
    ipk: float | None = None
    sks_lulus: int = 0
    sks_d: int = 0
    rencana_sks: int = 20
    nama: str = ''
    nim: str = ''


class AdvisingNotePayload(BaseModel):
    note: str = ''
    status_bimbingan: str | None = None
    author: str = ''


app = FastAPI(
    title='AADSS Universitas Airlangga API',
    description='API lokal untuk Academic Advising Decision Support System (AADSS) Universitas Airlangga.',
    version='2.0.0',
)


@app.get('/api/health')
def health() -> dict[str, Any]:
    store.refresh()
    u5 = store.univ_df[store.univ_df.periode == 5]
    return {
        'status': 'ok',
        'validation_ok': store.validation_ok,
        'students_si': len(store.students),
        'advisors_si': len(store.si_advisors),
        'students_fst': len(store.students_fst),
        'faculties_unair': int(u5.kode_fakultas.nunique()),
        'prodi_unair': int(u5.prodi.nunique()),
        'storage_mode': 'upstash-redis' if _upstash_creds() else 'local-json',
    }


@app.get('/api/meta')
def get_meta() -> dict[str, Any]:
    store.refresh()
    prodi_list = []
    for p in store.fst_structure['prodi_s1']:
        prodi_list.append({
            'departemen': p['departemen'],
            'prodi': p['prodi'],
            'kps': p['kps'],
            'jumlah_dosen_wali': len(p['dosen_wali']),
            'dosen_wali': p['dosen_wali'],
            'jumlah_mahasiswa': p['jumlah_mahasiswa'],
            'ada_prioritas': p.get('ada_prioritas', True),
            'cakupan_eskalasi': (
                'Akademik Fakultas & Akademik Universitas (Ada Prioritas)'
                if p.get('ada_prioritas', True)
                else 'Akademik Fakultas saja (0 Prioritas)'
            ),
        })
    u5 = store.univ_df[store.univ_df.periode == 5]
    return {
        'title': 'AADSS Universitas Airlangga',
        'subtitle': 'Academic Advising Decision Support System · Monitoring Perwalian dan Evaluasi Studi Berjenjang.',
        'course_credit': 'Tugas Mata Kuliah Inovasi Sistem Informasi dan Teknologi',
        'periods': PERIODS,
        'roles': ROLE_DEFS,
        'advising_statuses': VALID_ADVISING_STATUSES,
        'si_advisors': store.si_advisors,
        'si_meta': store.si_meta,
        'fst_structure': {
            'fakultas': store.fst_structure['fakultas'],
            'universitas': store.fst_structure['universitas'],
            'kampus': store.fst_structure['kampus'],
            'pimpinan': store.fst_structure['pimpinan'],
            'prodi_s1': prodi_list,
        },
        'unair_structure': store.univ_structure,
        'pedoman': {
            'risk_criteria': RISK_CRITERIA_GUIDE,
            'role_focus': ROLE_PEDOMAN_FOCUS,
            'alert_labels': ALERT_LABELS,
            'krs_table': [
                {'ips': 'Kurang dari 2,00', 'sks': 15},
                {'ips': '2,00 - 2,50', 'sks': 18},
                {'ips': '2,51 - 3,00', 'sks': 20},
                {'ips': 'Lebih dari 3,00', 'sks': 24},
            ],
            'evaluasi_rules': [
                {'tahap': 'Evaluasi I (Akhir Semester 4)', 'syarat': 'Minimal 40 SKS lulus dan IPK >= 2,00', 'status': 'Prioritas jika belum terpenuhi'},
                {'tahap': 'Evaluasi II (Akhir Semester 8)', 'syarat': 'Minimal 80 SKS lulus dan IPK >= 2,00', 'status': 'Prioritas jika belum terpenuhi'},
                {'tahap': 'Evaluasi III (Batas Studi 14 Semester)', 'syarat': '144 SKS lulus, IPK >= 2,00, nilai D <= 20%, maks 14 semester tanpa cuti', 'status': 'Prioritas jika melewati atau estimasi > 14 sem'},
            ],
        },
        'rules': RULES,
        'stats': {
            'students_si': len(store.students),
            'advisors_si': len(store.si_advisors),
            'students_fst': len(store.students_fst),
            'summaries_fst': len(store.summaries_fst),
            'grades_si': len(store.grades),
            'total_prodi_fst': len(prodi_list),
            'total_dosen_fst': sum(p['jumlah_dosen_wali'] for p in prodi_list),
            'total_faculties_unair': int(u5.kode_fakultas.nunique()),
            'total_prodi_unair': int(u5.prodi.nunique()),
            'total_students_unair': int(u5.mahasiswa.sum()),
            'priority_prodi_unair': int((u5.prioritas > 0).sum()),
            'validation_ok': store.validation_ok,
        },
        'sample_nims': [
            {'nim': str(r.nim), 'nama': r.nama, 'dosen_wali': r.dosen_wali}
            for r in store.students.head(8).itertuples()
        ],
    }


@app.get('/api/dosen-wali')
def get_dosen_wali(
    period: int = Query(5),
    advisor: str | None = Query(None),
    status: str | None = Query(None),
    q: str | None = Query(None),
) -> dict[str, Any]:
    _validate_period(period)
    store.refresh()
    active_advisor = advisor if advisor in store.si_advisors else store.si_advisors[0]
    all_rows = _cohort_rows(period, advisor=active_advisor)
    filtered = _filter_rows(all_rows, status=status, q=q)
    return {
        'period': period,
        'advisor': active_advisor,
        'advisors': store.si_advisors,
        'kpis': _count_status(all_rows),
        'advising_progress': {
            st_name: sum(1 for r in all_rows if r['status_bimbingan'] == st_name)
            for st_name in VALID_ADVISING_STATUSES
        },
        'filtered_total': len(filtered),
        'students': filtered,
    }


@app.get('/api/student/{nim}')
def get_student_detail(
    nim: str,
    period: int = Query(5),
    planned_sks: int | None = Query(None),
) -> dict[str, Any]:
    _validate_period(period)
    store.refresh()
    nim = nim.strip()
    si_match = store.students[store.students.nim == nim]
    if not si_match.empty:
        student = next(si_match.itertuples())
        summary = semester_summary(store.grades, store.catalog, nim, period - 1)
        cap = max_credits(summary['ips'])
        planned = cap if planned_sks is None else max(0, min(60, int(planned_sks)))
        result = analyze(Snapshot(period, summary['ips'], summary['ipk'], summary['sks_lulus'], summary['sks_d'], planned, student.nama, nim))
        history = [
            _clean_dict(semester_summary(store.grades, store.catalog, nim, s))
            for s in range(1, period)
        ]
        available = store.grades[(store.grades.nim == nim) & (store.grades.semester < period)].copy()
        effective = transcript_at(store.grades, nim, period - 1)
        eff_pairs = set(zip(effective.kode, effective.semester))
        merged = available.merge(store.catalog[['kode', 'nama', 'sks']], on='kode')
        courses = [
            {
                'semester': int(row.semester),
                'kode': row.kode,
                'nama': row.nama,
                'sks': int(row.sks),
                'nilai': row.nilai,
                'berlaku': (row.kode, row.semester) in eff_pairs,
            }
            for row in merged.itertuples()
        ]
        base_note = getattr(student, 'catatan_perwalian', student.pertimbangan_dosen_wali)
        base_status = getattr(student, 'status_bimbingan', 'Belum Konsultasi')
        latest_note, status_bimbingan, notes_history = _student_note_overlay(nim, base_note, base_status, student.dosen_wali)
        return _clean_dict({
            'period': period,
            'source': 'si_detail',
            'student': {
                'nim': str(student.nim),
                'nama': student.nama,
                'prodi': student.prodi,
                'departemen': student.departemen,
                'dosen_wali': student.dosen_wali,
                'pertimbangan_dosen_wali': student.pertimbangan_dosen_wali,
                'catatan_perwalian': latest_note,
                'status_bimbingan': status_bimbingan,
                'skenario': getattr(student, 'skenario', ''),
            },
            'notes_history': notes_history,
            'planned_sks': planned,
            'analysis': result,
            'history': history,
            'courses': courses,
        })

    fst_match = store.students_fst[store.students_fst.nim == nim]
    if not fst_match.empty:
        student = next(fst_match.itertuples())
        hist_df = store.summaries_fst[(store.summaries_fst.nim == nim) & (store.summaries_fst.semester < period)].sort_values('semester')
        if hist_df.empty:
            raise HTTPException(status_code=404, detail='Ringkasan KHS tidak ditemukan untuk periode ini.')
        latest = hist_df.iloc[-1]
        ips, ipk = float(latest['ips']), float(latest['ipk'])
        sks_lulus, sks_d = int(latest['sks_lulus']), int(latest['sks_d'])
        cap = max_credits(ips)
        planned = cap if planned_sks is None else max(0, min(60, int(planned_sks)))
        result = analyze(Snapshot(period, ips, ipk, sks_lulus, sks_d, planned, student.nama, nim))
        history = [
            _clean_dict({
                'semester': int(r.semester),
                'ips': float(r.ips),
                'ipk': float(r.ipk),
                'sks_diambil': int(getattr(r, 'sks_diambil', 0)),
                'sks_lulus': int(r.sks_lulus),
                'sks_baru_lulus': int(getattr(r, 'sks_baru_lulus', 0)),
                'sks_d': int(r.sks_d),
            })
            for r in hist_df.itertuples()
        ]
        base_note = getattr(student, 'catatan_perwalian', student.pertimbangan_dosen_wali)
        base_status = getattr(student, 'status_bimbingan', 'Belum Konsultasi')
        latest_note, status_bimbingan, notes_history = _student_note_overlay(nim, base_note, base_status, student.dosen_wali)
        return _clean_dict({
            'period': period,
            'source': 'fst_summary',
            'student': {
                'nim': str(student.nim),
                'nama': student.nama,
                'prodi': student.prodi,
                'departemen': student.departemen,
                'kps': student.kps,
                'dosen_wali': student.dosen_wali,
                'pertimbangan_dosen_wali': student.pertimbangan_dosen_wali,
                'catatan_perwalian': latest_note,
                'status_bimbingan': status_bimbingan,
                'skenario': '',
            },
            'notes_history': notes_history,
            'planned_sks': planned,
            'analysis': result,
            'history': history,
            'courses': [],
        })

    raise HTTPException(status_code=404, detail='NIM tidak ditemukan pada dataset simulasi AADSS UNAIR.')


@app.post('/api/student/{nim}/note')
def save_student_note(nim: str, payload: AdvisingNotePayload) -> dict[str, Any]:
    store.refresh()
    nim = nim.strip()
    match = store.students[store.students.nim == nim]
    if match.empty:
        match = store.students_fst[store.students_fst.nim == nim]
    if match.empty:
        raise HTTPException(status_code=404, detail='NIM mahasiswa tidak ditemukan.')
    student = next(match.itertuples())

    note_text = payload.note.strip()
    new_status = payload.status_bimbingan.strip() if payload.status_bimbingan else None
    if new_status and new_status not in VALID_ADVISING_STATUSES:
        raise HTTPException(status_code=400, detail=f'Status bimbingan harus salah satu dari {VALID_ADVISING_STATUSES}.')
    if not note_text and not new_status:
        raise HTTPException(status_code=400, detail='Isi catatan perwalian atau pilih pembaruan status bimbingan.')

    notes_db = _read_notes_store(force_refresh=True)
    entry = notes_db.get(nim, {'notes': [], 'status_bimbingan': getattr(student, 'status_bimbingan', 'Belum Konsultasi')})
    if note_text:
        entry.setdefault('notes', []).append({
            'timestamp': datetime.now().strftime('%d %b %Y · %H:%M'),
            'author': payload.author.strip() or student.dosen_wali,
            'text': note_text,
            'type': 'advisor_update',
        })
    if new_status:
        entry['status_bimbingan'] = new_status
    notes_db[nim] = entry
    _write_notes_store(notes_db)

    base_note = getattr(student, 'catatan_perwalian', student.pertimbangan_dosen_wali)
    base_status = getattr(student, 'status_bimbingan', 'Belum Konsultasi')
    latest_note, status_bimbingan, notes_history = _student_note_overlay(nim, base_note, base_status, student.dosen_wali)
    return {
        'saved': True,
        'nim': nim,
        'catatan_perwalian': latest_note,
        'status_bimbingan': status_bimbingan,
        'notes_history': notes_history,
    }


@app.post('/api/cek-individu')
def post_cek_individu(payload: CekIndividuPayload) -> JSONResponse:
    sem = payload.semester_akan
    snap = Snapshot(
        semester_akan=sem,
        ips=None if sem == 1 else payload.ips,
        ipk=None if sem == 1 else payload.ipk,
        sks_lulus=0 if sem == 1 else payload.sks_lulus,
        sks_d=0 if sem == 1 else payload.sks_d,
        rencana_sks=payload.rencana_sks,
        nama=payload.nama.strip(),
        nim=payload.nim.strip(),
    )
    errors = validate_snapshot(snap)
    if errors:
        return JSONResponse(status_code=422, content={'valid': False, 'errors': errors})
    result = analyze(snap)
    return JSONResponse(status_code=200, content={'valid': True, 'analysis': _clean_dict(result)})


@app.get('/api/kps')
def get_kps(
    period: int = Query(5),
    advisor: str | None = Query(None),
    status: str | None = Query(None),
    q: str | None = Query(None),
) -> dict[str, Any]:
    _validate_period(period)
    all_rows = _cohort_rows(period)
    advisor_summary = []
    for adv in store.si_advisors:
        sub = [r for r in all_rows if r['dosen_wali'] == adv]
        cnt = _count_status(sub)
        advisor_summary.append({
            'dosen_wali': adv,
            'mahasiswa_wali': cnt['total'],
            'tanpa_peringatan': cnt['tanpa_peringatan'],
            'perhatian': cnt['perhatian'],
            'prioritas': cnt['prioritas'],
            'sudah_disetujui': sum(1 for r in sub if r['status_bimbingan'] == 'KRS Disetujui'),
        })
    trend = [{'period': p, **_count_status(_cohort_rows(p, with_notes=False))} for p in PERIODS]
    pool = all_rows
    if advisor and advisor not in ('Semua Dosen Wali', ''):
        pool = [r for r in pool if r['dosen_wali'] == advisor]
    follow_pool = pool if status == 'Tanpa peringatan' else [r for r in pool if r['tingkat'] > 0]
    return {
        'period': period,
        'prodi': store.si_meta['prodi'],
        'kps': store.si_meta['kps'],
        'selected_advisor': advisor or 'Semua Dosen Wali',
        'kpis': _count_status(all_rows),
        'advisor_summary': advisor_summary,
        'trend': trend,
        'alert_frequency': _alert_frequency(all_rows),
        'follow_up': _filter_rows(follow_pool, status=status, q=q),
        'all_students': _filter_rows(pool, status=status, q=q),
    }


@app.get('/api/fakultas')
def get_fakultas(
    period: int = Query(5),
    prodi: str | None = Query(None),
    status: str | None = Query(None),
    q: str | None = Query(None),
) -> dict[str, Any]:
    _validate_period(period)
    full_rows = _faculty_rows(period)
    active_rows = _faculty_rows(period, prodi=prodi) if prodi and prodi != 'Semua Program Studi S1 FST (8 Prodi)' else full_rows
    cases = _evaluation_cases(full_rows)
    active_cases = _evaluation_cases(active_rows)

    prodi_summary = []
    for meta in store.fst_structure['prodi_s1']:
        p_name = meta['prodi']
        sub = [r for r in full_rows if r['prodi'] == p_name]
        cnt = _count_status(sub)
        eval_nims = {c['nim'] for c in cases if c['prodi'] == p_name}
        prodi_summary.append({
            'departemen': meta['departemen'],
            'prodi': p_name,
            'kps': meta['kps'],
            'dosen_wali': len(meta['dosen_wali']),
            'mahasiswa': cnt['total'],
            'tanpa_peringatan': cnt['tanpa_peringatan'],
            'perhatian': cnt['perhatian'],
            'prioritas': cnt['prioritas'],
            'mahasiswa_evaluasi': len(eval_nims),
            'eskalasi_universitas': cnt['prioritas'] > 0,
            'status_eskalasi': (
                'Masuk Akademik Universitas' if cnt['prioritas'] > 0 else 'Selesai di Fakultas (0 Prioritas)'
            ),
        })

    trend = [{'period': p, **_count_status(_faculty_rows(p, prodi=prodi))} for p in PERIODS]
    return {
        'period': period,
        'selected_prodi': prodi or 'Semua Program Studi S1 FST (8 Prodi)',
        'prodi_options': ['Semua Program Studi S1 FST (8 Prodi)'] + store.fst_prodi_names,
        'kpis': _count_status(active_rows),
        'prodi_summary': prodi_summary,
        'trend': trend,
        'alert_frequency': _alert_frequency(active_rows),
        'evaluation_cases': active_cases,
        'students': _filter_rows(active_rows, status=status, q=q),
        'integrity': {
            'validation_ok': store.validation_ok,
            'total_prodi': len(store.fst_prodi_names),
            'total_dosen': sum(len(p['dosen_wali']) for p in store.fst_structure['prodi_s1']),
            'total_students': len(store.students_fst),
            'total_summaries': len(store.summaries_fst),
            'si_students': len(store.students),
            'si_grades': len(store.grades),
        },
    }


@app.get('/api/universitas')
def get_universitas(
    period: int = Query(5),
    campus: str = Query('Semua'),
    faculty: str | None = Query(None),
    only_priority: bool = Query(False),
) -> dict[str, Any]:
    _validate_period(period)
    store.refresh()
    df_period = store.univ_df[store.univ_df.periode == period].copy()

    # Ringkasan 3 Kampus (A, B, C)
    campus_summary = []
    for k_block in store.univ_structure['kampus_list']:
        k_name = k_block['kampus']
        sub = df_period[df_period.kampus == k_name]
        tot = int(sub.mahasiswa.sum())
        prio = int(sub.prioritas.sum())
        campus_summary.append({
            'kampus': k_name,
            'lokasi': k_block['lokasi'],
            'fokus': k_block['fokus'],
            'jumlah_fakultas': int(sub.kode_fakultas.nunique()),
            'jumlah_prodi': int(sub.prodi.nunique()),
            'prodi_prioritas': int((sub.prioritas > 0).sum()),
            'mahasiswa': tot,
            'tanpa_peringatan': int(sub.tanpa_peringatan.sum()),
            'perhatian': int(sub.perhatian.sum()),
            'prioritas': prio,
            'rasio_prioritas': round(prio / tot * 100, 1) if tot else 0.0,
        })

    scoped = df_period if campus in ('Semua', '', None) else df_period[df_period.kampus == campus]
    if faculty and faculty not in ('Semua Fakultas', ''):
        scoped_prodi = scoped[scoped.kode_fakultas == faculty]
    else:
        scoped_prodi = scoped

    # Tabel Fakultas (dalam filter kampus)
    faculty_table = []
    for (k_name, kode_f, nama_f), grp in scoped.groupby(['kampus', 'kode_fakultas', 'fakultas'], sort=False):
        tot = int(grp.mahasiswa.sum())
        prio = int(grp.prioritas.sum())
        faculty_table.append({
            'kampus': k_name,
            'kode_fakultas': kode_f,
            'fakultas': nama_f,
            'jumlah_prodi': int(grp.prodi.nunique()),
            'prodi_prioritas': int((grp.prioritas > 0).sum()),
            'jumlah_dosen_wali': int(grp.jumlah_dosen_wali.sum()),
            'mahasiswa': tot,
            'tanpa_peringatan': int(grp.tanpa_peringatan.sum()),
            'perhatian': int(grp.perhatian.sum()),
            'prioritas': prio,
            'mahasiswa_evaluasi': int(grp.mahasiswa_evaluasi.sum()),
            'rasio_prioritas': round(prio / tot * 100, 1) if tot else 0.0,
        })
    faculty_table.sort(key=lambda r: (-r['prioritas'], r['kampus'], r['kode_fakultas']))

    prodi_filtered = scoped_prodi[scoped_prodi.prioritas > 0] if only_priority else scoped_prodi
    prodi_table = []
    for row in prodi_filtered.itertuples():
        tot = int(row.mahasiswa)
        prio = int(row.prioritas)
        prodi_table.append({
            'kampus': row.kampus,
            'kode_fakultas': row.kode_fakultas,
            'fakultas': row.fakultas,
            'prodi': row.prodi,
            'dosen_wali': int(row.jumlah_dosen_wali),
            'mahasiswa': tot,
            'tanpa_peringatan': int(row.tanpa_peringatan),
            'perhatian': int(row.perhatian),
            'prioritas': prio,
            'mahasiswa_evaluasi': int(row.mahasiswa_evaluasi),
            'proporsi_prioritas': round(prio / tot * 100, 1) if tot else 0.0,
            'status_eskalasi': 'Prioritas Universitas' if prio > 0 else 'Selesai di Fakultas (0 Prioritas)',
        })
    prodi_table.sort(key=lambda r: (-r['prioritas'], r['kampus'], r['kode_fakultas'], r['prodi']))

    # Tren lintas periode
    trend = []
    for p in PERIODS:
        p_df = store.univ_df[store.univ_df.periode == p]
        if campus not in ('Semua', '', None):
            p_df = p_df[p_df.kampus == campus]
        if faculty and faculty not in ('Semua Fakultas', ''):
            p_df = p_df[p_df.kode_fakultas == faculty]
        trend.append({
            'period': p,
            'total': int(p_df.mahasiswa.sum()),
            'tanpa_peringatan': int(p_df.tanpa_peringatan.sum()),
            'perhatian': int(p_df.perhatian.sum()),
            'prioritas': int(p_df.prioritas.sum()),
            'prodi_prioritas_count': int((p_df.prioritas > 0).sum()),
        })

    active_kpis = {
        'total': int(scoped_prodi.mahasiswa.sum()),
        'tanpa_peringatan': int(scoped_prodi.tanpa_peringatan.sum()),
        'perhatian': int(scoped_prodi.perhatian.sum()),
        'prioritas': int(scoped_prodi.prioritas.sum()),
        'total_fakultas': int(scoped_prodi.kode_fakultas.nunique()),
        'total_prodi': int(scoped_prodi.prodi.nunique()),
        'priority_prodi_count': int((scoped_prodi.prioritas > 0).sum()),
    }

    return {
        'period': period,
        'anonymized': True,
        'selected_campus': campus or 'Semua',
        'selected_faculty': faculty or 'Semua Fakultas',
        'only_priority': only_priority,
        'campus_summary': campus_summary,
        'kpis': active_kpis,
        'faculty_table': faculty_table,
        'prodi_table': prodi_table,
        'trend': trend,
    }


@app.get('/api/mahasiswa/{nim}')
def get_mahasiswa_portal(
    nim: str,
    period: int = Query(5),
    planned_sks: int | None = Query(None),
) -> dict[str, Any]:
    detail = get_student_detail(nim=nim, period=period, planned_sks=planned_sks)
    advisor = detail['student']['dosen_wali']
    detail['advising_steps'] = [
        f'Konsultasikan strategi studi dan rencana KRS dengan dosen wali ({advisor}), termasuk seluruh peringatan yang terdeteksi.',
        'Isi KRS yang telah dikonsultasikan pada Cyber Campus menggunakan user ID masing-masing.',
        'Laporkan ke dosen wali untuk approval KRS. Perubahan hanya dilakukan pada masa KPRS atas persetujuan dosen wali.',
    ]
    return detail


@app.get('/api/export.csv')
def export_csv(
    scope: str = Query('dosen_wali'),
    period: int = Query(5),
    advisor: str | None = Query(None),
    prodi: str | None = Query(None),
    status: str | None = Query(None),
    q: str | None = Query(None),
) -> Response:
    _validate_period(period)
    if scope == 'dosen_wali':
        rows = _filter_rows(_cohort_rows(period, advisor=advisor), status=status, q=q)
        fields = ['nim', 'nama', 'dosen_wali', 'ips', 'ipk', 'sks_lulus', 'sks_d', 'batas_sks', 'status_singkat', 'status_bimbingan', 'catatan_perwalian']
        fname = f'aadss_dosen_wali_sem{period}.csv'
    elif scope == 'kps':
        rows = _filter_rows(_cohort_rows(period, advisor=advisor), status=status, q=q)
        fields = ['nim', 'nama', 'dosen_wali', 'ips', 'ipk', 'sks_lulus', 'batas_sks', 'status_singkat', 'status_bimbingan', 'catatan_perwalian']
        fname = f'aadss_kps_si_sem{period}.csv'
    elif scope == 'fakultas':
        rows = _filter_rows(_faculty_rows(period, prodi=prodi), status=status, q=q)
        fields = ['departemen', 'prodi', 'nim', 'nama', 'dosen_wali', 'ips', 'ipk', 'sks_lulus', 'batas_sks', 'status_singkat', 'alasan']
        fname = f'aadss_fakultas_fst_sem{period}.csv'
    else:
        raise HTTPException(status_code=400, detail='Scope ekspor tidak dikenali.')

    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=fields, extrasaction='ignore')
    writer.writeheader()
    writer.writerows(rows)
    return Response(
        content=buf.getvalue().encode('utf-8-sig'),
        media_type='text/csv; charset=utf-8',
        headers={'Content-Disposition': f'attachment; filename="{fname}"'},
    )


@app.get('/api/data-file/{filename}')
def download_data_file(filename: str, role: str = Query('Mahasiswa')) -> FileResponse:
    public_files = {
        'kurikulum_2021.csv': ROOT / 'data' / 'kurikulum_2021.csv',
        'universitas_unair.csv': ROOT / 'data' / 'universitas_unair.csv',
    }
    identified_files = {
        'mahasiswa.csv': ROOT / 'data' / 'mahasiswa.csv',
        'nilai.csv': ROOT / 'data' / 'nilai.csv',
        'ringkasan_semester.csv': ROOT / 'data' / 'ringkasan_semester.csv',
        'mahasiswa_fst.csv': ROOT / 'data' / 'mahasiswa_fst.csv',
        'ringkasan_fst.csv': ROOT / 'data' / 'ringkasan_fst.csv',
    }
    pdf_path = ROOT / 'docs' / 'pedoman_fst_2024_2025.pdf'
    if filename == 'Pedoman-Pendidikan-FST-2024-2025-1.pdf' and pdf_path.exists():
        return FileResponse(pdf_path, media_type='application/pdf', filename=filename)
    if filename in public_files:
        return FileResponse(public_files[filename], media_type='text/csv', filename=filename)
    if filename in identified_files:
        if role not in IDENTIFIED_DATA_ROLES:
            raise HTTPException(status_code=403, detail='Berkas data per mahasiswa hanya tersedia untuk Dosen Wali, KPS, dan Akademik Fakultas.')
        return FileResponse(identified_files[filename], media_type='text/csv', filename=filename)
    raise HTTPException(status_code=404, detail='Berkas tidak ditemukan.')


if STATIC_DIR.exists():
    app.mount('/static', StaticFiles(directory=str(STATIC_DIR)), name='static')


@app.get('/')
def serve_index() -> FileResponse:
    index_path = STATIC_DIR / 'index.html'
    if not index_path.exists():
        raise HTTPException(status_code=404, detail='Frontend belum tersedia.')
    return FileResponse(index_path, media_type='text/html; charset=utf-8')


if __name__ == '__main__':
    import uvicorn

    uvicorn.run('web.server:app', host='127.0.0.1', port=8000, reload=False)
