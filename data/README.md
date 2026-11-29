# Skema data masukan

Tabel CSV di `data/raw/` (atau folder lain yang diberikan lewat `--input`). Data asli tidak disimpan di repositori.

| Berkas | Kolom | Keterangan |
|---|---|---|
| `roster.csv` | cls, pid | Seluruh mahasiswa dalam kohort (n = 218 pada artikel). |
| `activity.csv` | cls, pid, session, category, action, count | Satu baris per kombinasi sesi, kategori (Materi, Tugas, Video Conference, Quiz), dan aksi (view, download). |
| `tasks.csv` | cls, pid, task_id, score, valid, weight | Nilai tugas. `valid` = True jika berkas dapat dinilai. |
| `exams.csv` | cls, pid, exam, status, score | UTS dan UAS. `status` = scored atau missing. |
| `ess.csv` | cls, pid, interaksi, feedback, presensi | Tiga komponen Engagement Score, skala 0–100. |

`pid` harus pseudonim (lihat `la_analysis/pseudonym.py`), bukan NIM.
