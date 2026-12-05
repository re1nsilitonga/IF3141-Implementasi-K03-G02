# Sistem Pengelolaan Dokumen dan Templat Tender Terpusat — PT Hizwell Sejahtera Indonesia

Implementasi sistem informasi Tugas Besar IF3141 Sistem Informasi, dibangun dengan Odoo 17 Community dan PostgreSQL 16 di Docker.

## Identitas Kelompok

| Keterangan | Informasi |
| --- | --- |
| Nama kelompok | Kelompok 02 |
| Nomor kelompok | G02 |
| Nomor kelas | K03 |
| Nama sistem | Sistem Pengelolaan Dokumen dan Templat Tender Terpusat |
| Nama aplikasi di Odoo | Dokumen Hizwell |
| Perusahaan | PT Hizwell Sejahtera Indonesia |

### Anggota

| No | Nama | NIM |
|---|---|---|
| 1 | Faiq Azzam Nafidz | 13524003 |
| 2 | Marcel Luther Sitorus | 13524063 |
| 3 | Reinsen Silitonga | 13524093 |
| 4 | Reynard Anderson Wijaya | 13524111 |
| 5 | Muh. Hartawan Haidir | 13524147 |

## Deskripsi Sistem

PT Hizwell Sejahtera Indonesia adalah perusahaan pengadaan yang mengikuti tender, menyusun penawaran, menerbitkan PO dan surat, serta mengurus dokumen impor untuk setiap pesanan pelanggan. Sebelumnya dokumen tersebar di komputer masing-masing staf dan surel, dengan penamaan berkas yang tidak seragam. Akibatnya dokumen sulit dicari, templat penawaran dan surat sering memakai versi lama, dan kelengkapan dokumen tender maupun pesanan sulit dipantau. Sistem ini menjadi satu tempat terpusat untuk menyimpan, menamai, mencari, dan memantau seluruh dokumen tersebut, yang dikelompokkan per proyek tender dan per pesanan.

Sistem dibangun sebagai lima modul Odoo yang dikembangkan dari nol (*custom add-ons from scratch*) dan dikumpulkan dalam satu aplikasi, **Dokumen Hizwell**. Fiturnya meliputi unggah dan pencarian dokumen PDF dengan penamaan baku (FR-01), hak akses melihat atau mengubah per proyek dan pesanan (FR-02), templat penawaran yang harus disetujui Direktur Wilayah beserta penyusunan dokumen penawaran (FR-03, FR-09), pembuatan PO dan surat dari templat baku lengkap dengan PDF dan riwayat revisi (FR-04, FR-05), serta daftar periksa dokumen tender, status dokumen pesanan, dan laporan kelengkapan (FR-06 sampai FR-08). Ketentuan perusahaan juga diterapkan langsung di sistem. Data hanya dapat diarsipkan, dan penghapusan permanen hanya boleh dilakukan Direktur Utama (QR-01). Dokumen keuangan dan impor disimpan selama masa retensi 10 tahun dan tidak dapat dihapus selama masa itu (CR-02).

Sistem memiliki empat peran sesuai jabatan di perusahaan: Staf Sales dan Marketing, Staf Administrasi, Direktur Wilayah, dan Direktur Utama. Rincian hak tiap peran ada di bagian [Grup jabatan dan hak akses](#grup-jabatan-dan-hak-akses).

## Cara Menjalankan Sistem

### Prasyarat

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (Windows/Mac) atau Docker Engine (Linux) dalam keadaan menyala
- Git
- Port **8069** belum dipakai aplikasi lain

> Contoh perintah di bawah memakai Command Prompt Windows. Di Linux, Mac, atau WSL, ganti `copy` dengan `cp` dan `type` dengan `cat`.

### 1. Clone repository

```bash
git clone https://github.com/re1nsilitonga/IF3141-Implementasi-K03-G02.git
cd IF3141-Implementasi-K03-G02
```

Hasil yang diharapkan: folder `IF3141-Implementasi-K03-G02` terbentuk dan terminal sudah berada di dalamnya.

![Clone repository](docs/img/00_clone.png)

### 2. Siapkan berkas `.env`

```bash
copy .env.example .env
```

Isi bawaan sudah bisa dipakai untuk mencoba sistem secara lokal. Ubah `POSTGRES_PASSWORD` bila perlu, dan ubah `ODOO_PORT` bila port 8069 sudah terpakai.

Hasil yang diharapkan:

![Menyalin .env](docs/img/01_salin_env.png)

### 3. Jalankan container

```bash
docker compose up -d
docker compose ps
```

Pada start pertama, Odoo membuat database `odoo_app` (nama diambil dari `ODOO_DB_NAME`). Tunggu sekitar 30 detik sampai inisialisasi selesai.

Hasil yang diharapkan: container `db` berstatus *healthy* dan `web` berstatus *Up*.

![docker compose up](docs/img/02_compose_up.png)

### 4. Pasang modul Hizwell

```bash
docker compose run --rm web odoo -d odoo_app --without-demo=all --stop-after-init -i hizwell_base,hizwell_dokumen,hizwell_penawaran,hizwell_po_surat,hizwell_status
docker compose restart web
```

Odoo memasang kelima modul sesuai urutan ketergantungannya. Akun contoh untuk keempat peran juga dibuat pada langkah ini (lihat [Kredensial](#kredensial)).

Hasil yang diharapkan: log diakhiri dengan `Modules loaded.` tanpa baris `ERROR`.

![Instalasi modul](docs/img/03_instal_modul.png)

### 5. Buka Odoo di browser

Buka http://localhost:8069.

Hasil yang diharapkan: halaman login Odoo muncul.

![Halaman login](docs/img/04_halaman_login.png)

### 6. Login sebagai admin dan periksa instalasi

Login dengan `admin` / `admin`, lalu klik ikon kisi di kiri atas.

Hasil yang diharapkan: aplikasi **Dokumen Hizwell** muncul di menu aplikasi.

![Menu aplikasi](docs/img/05_menu_aplikasi.png)

Di **Apps**, hapus filter *Apps* lalu cari "Hizwell". Kelima modul seharusnya terpasang.

![Modul terpasang](docs/img/06_modul_terpasang.png)

Di **Settings > Users & Companies > Users**, keempat akun peran seharusnya sudah ada.

![Daftar pengguna](docs/img/07_daftar_pengguna.png)

### 7. Login dengan akun tiap peran

Logout, lalu login dengan salah satu akun di bagian [Kredensial](#kredensial) dan buka **Dokumen Hizwell**. Menu yang tampil menyesuaikan peran. Contohnya, menu **Konfigurasi** (Hak Akses Dokumen, Pelanggan dan Vendor, Jenis Dokumen) hanya muncul untuk Direktur Utama.

| Peran | Hasil yang diharapkan |
|---|---|
| Staf Sales dan Marketing (`staf.sales`) | ![Staf Sales](docs/img/08_role_staf_sales.png) |
| Staf Administrasi (`staf.administrasi`) | ![Staf Administrasi](docs/img/09_role_staf_administrasi.png) |
| Direktur Wilayah (`direktur.wilayah`) | ![Direktur Wilayah](docs/img/10_role_direktur_wilayah.png) |
| Direktur Utama (`direktur.utama`) | ![Direktur Utama](docs/img/11_role_direktur_utama.png) |

### Menghentikan sistem

```bash
docker compose down      # data tetap tersimpan
docker compose down -v   # menghapus SELURUH data
```

## Kredensial

Semua akun dibuat otomatis saat modul `hizwell_base` dipasang (`custom_addons/hizwell_base/data/pengguna_data.xml`). Nama orang pada akun contoh adalah fiktif.

| Peran | Nama | Login | Password |
|---|---|---|---|
| Staf Sales dan Marketing | Dimas Pratama | `staf.sales` | `12345678` |
| Staf Administrasi | Rina Marlina | `staf.administrasi` | `12345678` |
| Direktur Wilayah | Agus Santoso | `direktur.wilayah` | `12345678` |
| Direktur Utama | Hendra Wijaya | `direktur.utama` | `12345678` |
| Administrator Odoo (teknis) | Administrator | `admin` | `admin` |

Akun `admin` juga termasuk grup Direktur Utama. Untuk deployment sungguhan, ganti semua password di atas atau arsipkan akun contoh.

Catatan hak akses: data proyek dan pesanan hanya terlihat oleh pengguna yang diberi hak akses pada proyek/pesanan tersebut, atau oleh pembuatnya. Agar peran lain bisa melihat data yang dibuat Direktur Utama, atur hak aksesnya di **Dokumen Hizwell > Konfigurasi > Hak Akses Dokumen**.

---

# Dokumentasi Teknis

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

## Upgrade modul

Setelah mengubah model atau data, jalankan perintah instalasi dengan `-u` sebagai pengganti `-i`. Direktur Utama memberi grup jabatan kepada pengguna baru di **Settings > Users** dan mengatur hak akses di **Dokumen Hizwell > Konfigurasi > Hak Akses Dokumen**.

## Tes

Jalankan tes kelima modul pada database terpisah:

```bash
docker compose run --rm web odoo -d odoo_test --without-demo=all --stop-after-init --test-enable \
  -i hizwell_base,hizwell_dokumen,hizwell_penawaran,hizwell_po_surat,hizwell_status \
  --test-tags /hizwell_base,/hizwell_dokumen,/hizwell_penawaran,/hizwell_po_surat,/hizwell_status
```

Ringkasan ada di baris terakhir log, misalnya `0 failed, 0 error(s) of 89 tests`. Untuk menjalankan ulang pada `odoo_test` yang sama, ganti `-i` dengan `-u`, atau pakai nama database baru agar mulai bersih.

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
| `docs/img/` | Screenshot untuk README |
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

---

# Kesimpulan dan Saran

## Kesimpulan

Sistem Pengelolaan Dokumen dan Templat Tender Terpusat berhasil diimplementasikan di Odoo 17 sebagai lima modul yang dikembangkan dari nol. Seluruh kebutuhan fungsional FR-01 sampai FR-09 dari Milestone 3 sudah tercakup, termasuk penyimpanan dokumen dengan penamaan baku, hak akses per proyek dan pesanan, templat penawaran dengan persetujuan, pembuatan PO dan surat, serta pemantauan kelengkapan dokumen. Batasan perusahaan juga sudah diterapkan, yaitu pengarsipan sebagai pengganti penghapusan dan retensi 10 tahun untuk dokumen keuangan dan impor. Perilaku tersebut diuji dengan 89 tes otomatis yang seluruhnya lulus. Dengan sistem ini, dokumen PT Hizwell Sejahtera Indonesia tidak lagi tersebar dan setiap peran hanya mengakses data yang menjadi bagiannya.

## Saran

Pengembangan berikutnya sebaiknya mencakup penjadwalan backup bulanan secara otomatis (saat ini masih dijalankan manual dengan skrip), pemasangan logo dan kop resmi perusahaan pada PDF, konfigurasi server surel agar notifikasi persetujuan terkirim ke surel pengguna, dan deployment ke server perusahaan dengan konfigurasi produksi (`config/odoo.prod.conf.example`) beserta HTTPS. Sebelum digunakan secara nyata, akun contoh juga perlu diganti dengan akun karyawan sebenarnya, disertai pelatihan singkat untuk tiap peran.
