# Analisis Learning Analytics: Jejak LMS, Engagement Score, dan Nilai

Kode analisis untuk artikel tentang jejak aktivitas LMS (Edlink) dan hubungannya dengan nilai tugas, UTS, dan UAS pada lima kelas Penelitian Pendidikan.

**Repositori ini tidak berisi data mahasiswa, NIM, nama, maupun kunci pseudonimisasi.**

## Isi

| Berkas | Fungsi |
|---|---|
| `la_analysis/pseudonym.py` | Pseudonim HMAC-SHA256 dari kelas dan NIM. Kunci dibaca dari variabel lingkungan. |
| `la_analysis/features.py` | Total tindakan, keteraturan, keluasan, dan proporsi tugas per mahasiswa. |
| `la_analysis/grades.py` | ESS, nilai tugas B, dan nilai akhir versi utama serta versi aktivitas. |
| `la_analysis/stats.py` | Spearman dengan CI Fisher z, korelasi parsial berbasis peringkat, dan q-value BH. |
| `la_analysis/clustering.py` | K-means (k = 3, n_init = 50, random_state = 42) pada fitur yang distandardisasi. |
| `scripts/run_analysis.py` | Menjalankan seluruh analisis dari tabel masukan dan menulis keluaran agregat. |
| `scripts/make_synthetic_data.py` | Membuat data acak dengan skema yang sama untuk menguji pipeline. |
| `tests/test_core.py` | Uji unit untuk fungsi inti. |

## Cara menjalankan

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pytest -q                                   # uji unit
python scripts/make_synthetic_data.py       # data acak untuk uji coba
python scripts/run_analysis.py --input data/synthetic --output outputs_synthetic
```

Untuk data asli, letakkan tabel sesuai `data/README.md` di `data/raw/`, lalu jalankan:

```bash
export PSEUDONYM_KEY_FILE=/path/ke/kunci_di_luar_repo   # hanya jika memakai pseudonimisasi
python scripts/run_analysis.py --input data/raw --output outputs
```

## Catatan metodologis

- **Nilai akhir versi utama:** `0,2·B + 0,1·ESS + 0,2·UTS + 0,5·UAS`. Versi sensitivitas mengganti komponen 10% dengan `0,5·ESS + 0,5·skor aktivitas`.
- **ESS:** `0,3·Interaksi + 0,3·Feedback + 0,4·Presensi`.
- **Keluarga uji BH:** q-value dihitung untuk seluruh uji dalam tabel keluaran. Keluarga uji di artikel memakai 29 uji; daftar uji di skrip ini harus disesuaikan jika dipakai untuk mereproduksi angka artikel.
- **CI:** hanya memakai pendekatan Fisher z. Koreksi Fieller yang dipakai artikel belum diimplementasikan di sini.
- **Keterbatasan:** mahasiswa tanpa nilai valid tidak dimasukkan ke analisis nilai akhir.

## Data dan privasi

- Data asli dan keluaran per mahasiswa tidak boleh di-commit. `.gitignore` sudah mengecualikan `data/raw/`, `outputs/`, dan `secret/`.
- Kunci HMAC tidak boleh disimpan di repositori. Simpan di luar repositori dan berikan lewat `PSEUDONYM_KEY_FILE`.

## Lisensi

[PENULIS PERLU MENENTUKAN LISENSI]
