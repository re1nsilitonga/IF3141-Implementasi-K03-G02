# Pengelolaan Dokumen dan Templat Tender Terpusat

Sistem pengelolaan dokumen dan templat tender terpusat untuk PT Hizwell Sejahtera Indonesia, dibangun di atas Odoo 17 Community dan PostgreSQL 16 (Docker). Tugas besar IF3141 Sistem Informasi, kelompok K03-G02.

## Modul

| Modul | Isi | Kebutuhan | Bergantung pada |
|---|---|---|---|
| `hizwell_base` | Proyek, pesanan, grup jabatan, hak akses per proyek/pesanan, kelas gabungan revisi dokumen | FR-02 | `base`, `mail`, `contacts` |
| `hizwell_dokumen` | Unggah dan pencarian dokumen PDF, penamaan baku, arsip, hapus permanen, retensi 10 tahun | FR-01, QR-01, CR-02 | `hizwell_base` |
| `hizwell_penawaran` | Templat penawaran dengan persetujuan Direktur Wilayah, dokumen penawaran | FR-03, FR-09 | `hizwell_base` |
| `hizwell_po_surat` | Dokumen PO dan surat dari templat baku, PDF, revisi | FR-04, FR-05 | `hizwell_base` |
| `hizwell_status` | Daftar periksa tender, status dokumen pesanan, laporan kelengkapan | FR-06, FR-07, FR-08 | `hizwell_base`, `hizwell_dokumen` |

Semua menu ada di aplikasi **Dokumen Hizwell**. Rincian modul dokumen ada di `custom_addons/hizwell_dokumen/README.md`.

## Grup jabatan dan hak akses

Hak membaca dan mengubah data mengikuti **hak akses per proyek atau pesanan** (Melihat atau Mengubah), yang hanya diatur oleh Direktur Utama. Pembuat proyek atau pesanan otomatis mendapat akses Mengubah.

| Grup | Ringkasan hak |
|---|---|
| Staf Sales dan Marketing | Membuat proyek, menyusun dokumen penawaran dan daftar periksa tender |
| Staf Administrasi | Membuat pesanan, surat, dan templat penawaran; memperbarui status dokumen pesanan; memulihkan data yang diarsipkan |
| Direktur Wilayah | Menyetujui templat penawaran dan revisi penawaran yang sudah dikirim; memverifikasi daftar periksa tender |
| Direktur Utama | Melihat dan mengubah semua data, mengatur hak akses dan konfigurasi, membuat PO, satu-satunya yang dapat menghapus permanen |

Sesuai QR-01: selain Direktur Utama hanya dapat mengarsipkan, bukan menghapus. Dokumen keuangan/impor (Invoice, Packing List, Bill of Lading, PIB, BST, Tagihan) hanya-lihat bagi selain Direktur Utama dan tidak dapat dihapus selama masa retensi 10 tahun (CR-02).

## Prasyarat

- Docker (Docker Desktop di Windows/Mac) dan Git
- Python 3.11, opsional, hanya untuk lint/IDE (bukan untuk menjalankan Odoo)

## Quick Start

```bash
cp .env.example .env        # Windows: copy .env.example .env
# ubah POSTGRES_PASSWORD di .env
docker compose up -d
```

Buka http://localhost:8069. Pada start pertama Odoo membuat database `odoo_app` (nama dari `ODOO_DB_NAME`); tunggu sampai halaman login muncul. Login awal: `admin` / `admin`. **Ganti password admin** setelah login.

## Instalasi modul

Pasang kelima modul sekaligus; Odoo mengurutkan sesuai ketergantungan (`hizwell_base`, lalu `hizwell_dokumen`, `hizwell_penawaran`, `hizwell_po_surat`, dan terakhir `hizwell_status`):

```bash
docker compose run --rm web odoo -d odoo_app --without-demo=all --stop-after-init \
  -i hizwell_base,hizwell_dokumen,hizwell_penawaran,hizwell_po_surat,hizwell_status
docker compose restart web
```

Upgrade setelah mengubah model atau data: ganti `-i` dengan `-u`. Setelah instalasi, Direktur Utama memberi pengguna grup jabatan (Settings > Users) dan mengatur hak akses di **Dokumen Hizwell > Konfigurasi > Hak Akses Dokumen**.

## Tes

Jalankan tes kelima modul pada database terpisah:

```bash
docker compose run --rm web odoo -d odoo_test --without-demo=all --stop-after-init --test-enable \
  -i hizwell_base,hizwell_dokumen,hizwell_penawaran,hizwell_po_surat,hizwell_status \
  --test-tags /hizwell_base,/hizwell_dokumen,/hizwell_penawaran,/hizwell_po_surat,/hizwell_status
```

Ringkasan ada di baris terakhir log, misalnya `0 failed, 0 error(s) of 84 tests`. Untuk menjalankan ulang pada `odoo_test` yang sama, ganti `-i` dengan `-u`, atau pakai nama database baru agar mulai bersih.

## Perintah harian

| Keperluan | Perintah |
|---|---|
| Mulai | `docker compose up -d` |
| Lihat log | `docker compose logs -f web` |
| Berhenti (data tetap) | `docker compose down` |
| Berhenti dan **MENGHAPUS data** | `docker compose down -v` |
| Setelah mengubah Python | `docker compose restart web` |
| Upgrade satu modul | `docker compose run --rm web odoo -d odoo_app -u hizwell_dokumen --stop-after-init` |

Catatan:

- Gunakan `docker compose run --rm web odoo ...`, bukan `exec`: hanya `run` melewati entrypoint yang memasang koneksi database dari `.env`.
- Perubahan XML dan Python dimuat ulang otomatis (`--dev=reload,xml`); perubahan model (field baru) tetap perlu upgrade modul.

## Backup dan restore (cadangan bulanan, QR-01)

Skrip di `scripts/` mencadangkan database dan filestore (berkas PDF) ke `dump/`, yang tidak di-commit. Untuk memenuhi QR-01, jalankan backup **setiap bulan** dan simpan hasilnya di luar server. Penjadwalan otomatis belum disediakan.

| Keperluan | Linux/Mac/WSL | Windows (Command Prompt) |
|---|---|---|
| Backup | `./scripts/export_db.sh` | `scripts\export_db.cmd` |
| Restore cadangan terbaru | `./scripts/import_db.sh` | `scripts\import_db.cmd` |
| Restore berkas tertentu | `./scripts/import_db.sh dump/odoo_backup_<waktu>.dump` | `scripts\import_db.cmd dump\odoo_backup_<waktu>.dump` |

- Hasil backup: `dump/odoo_backup_<YYYYMMDD_HHMMSS>.dump` dan `..._filestore.tar.gz`.
- Restore **menimpa** database `ODOO_DB_NAME`. Jika restore gagal, skrip berhenti dengan kode error dan `web` dibiarkan mati.
- Pulihkan ke nama database yang sama dengan saat backup, karena filestore Odoo disimpan per nama database.

## Data: XML untuk tim, dump untuk pribadi

- Data referensi bersama (mis. jenis dokumen) ditulis sebagai **XML** di modul agar bisa di-review dan sama di setiap mesin. Contoh: `custom_addons/hizwell_dokumen/data/jenis_dokumen_data.xml`.
- Dump database hanya untuk cadangan atau memindahkan state, bukan untuk berbagi data tim.

## Struktur folder

| Path | Isi |
|---|---|
| `custom_addons/` | Lima modul `hizwell_*` (di-mount ke `/mnt/extras-addons`) |
| `config/odoo.conf` | Konfigurasi Odoo untuk development |
| `config/odoo.prod.conf.example` | Contoh konfigurasi deployment (tidak dipakai compose) |
| `dump/` | Hasil backup (di-ignore git) |
| `scripts/` | Skrip backup/restore (`.sh` dan `.cmd`) |
| `.env.example` | Contoh variabel lingkungan; salin ke `.env` |

## IDE dan lint

Salin source Odoo agar editor bisa autocomplete (sekitar 70 MB; folder di-ignore git):

```bash
mkdir .odoo-src
docker compose run --rm -T --no-deps --entrypoint tar web cf - -C /usr/lib/python3/dist-packages --exclude=static --exclude=i18n --exclude=i18n_extra --exclude='l10n_*' --exclude='*.po' --exclude='*.pot' --exclude=demo --exclude=__pycache__ odoo | tar xf - -C .odoo-src
```

Lalu tambahkan di settings editor, mis. VS Code: `{ "python.analysis.extraPaths": ["./.odoo-src"] }`.

Lint (opsional, perlu Python 3.11):

```bash
python3.11 -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pylint --rcfile=.pylintrc custom_addons/hizwell_*
```

## Troubleshooting

- **Port 8069 terpakai**: ubah `ODOO_PORT` di `.env`, lalu `docker compose up -d`.
- **Docker belum menyala**: jalankan Docker Desktop atau daemon dulu.
- **`variable is missing a value`**: `.env` belum dibuat atau belum diisi.
- **Skrip `.sh` error `Permission denied` atau `\r`**: jalankan `chmod +x scripts/*.sh`; pastikan file memakai LF (`.gitattributes` sudah mengaturnya, clone ulang bila perlu).
- **Windows**: gunakan skrip `.cmd` dari Command Prompt, atau jalankan `.sh` di WSL.
- **Menu Dokumen Hizwell tidak muncul**: pastikan modul sudah terpasang dan pengguna punya salah satu grup jabatan Hizwell. Bila modul belum muncul di Apps, aktifkan Developer Mode lalu **Apps > Update Apps List**.
- **Gagal mengirim catatan atau menyetujui (`configure the sender's email address`)**: isi email pada akun pengguna.

## Keamanan: development vs deployment

Konfigurasi di repository ini untuk development lokal: kredensial dari `.env`, database tidak membuka port ke host, dan `admin_passwd` (master password database manager) sengaja tidak diset. Untuk deployment, mulai dari `config/odoo.prod.conf.example` (set `admin_passwd`, `list_db = False`, `proxy_mode`, worker, batas memori) dan jangan memakai `--dev`.
