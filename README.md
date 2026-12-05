# Sistem Pengelolaan Dokumen dan Templat Tender Terpusat

**PT Hizwell Sejahtera Indonesia**  
IF3141 Sistem Informasi — Tahun Akademik 2026/2027

## 1. Identitas Kelompok

| Keterangan | Informasi |
| --- | --- |
| Nama kelompok | Kelompok 02 |
| Nomor kelompok | G02 |
| Nomor kelas | K03 |
| Nama sistem | Sistem Pengelolaan Dokumen dan Templat Tender Terpusat |
| Perusahaan | PT Hizwell Sejahtera Indonesia |

### Anggota Kelompok

| NIM | Nama |
| --- | --- |
| 13524003 | Faiq Azzam Nafidz |
| 13524063 | Marcel Luther Sitorus |
| 13524093 | Reinsen Silitonga |
| 13524111 | Reynard Anderson Wijaya |
| 13524147 | Muh. Hartawan Haidir |

## 2. Deskripsi Sistem

Sistem Pengelolaan Dokumen dan Templat Tender Terpusat dikembangkan untuk mendukung proses tender dan penawaran harga (PB-01) serta pembelian, impor, dan serah terima barang (PB-02) di PT Hizwell Sejahtera Indonesia. Sistem ini merupakan solusi atas kebutuhan perusahaan terhadap penyimpanan dokumen tender dan pengadaan yang terpusat serta mudah ditelusuri (RQ-02), sekaligus penyeragaman format dan pemanfaatan kembali isi dokumen penawaran (RQ-03). Dokumen dikelola berdasarkan proyek dan pesanan dengan penamaan baku, sehingga informasi terkait dapat dicari dan ditelusuri melalui satu aplikasi.

Sistem menyediakan pengelolaan dokumen PDF, pembuatan penawaran, purchase order (PO), dan surat berdasarkan templat, persetujuan templat penawaran, daftar periksa tender, pembaruan status dokumen pesanan, serta laporan kelengkapan dokumen. Akses dibatasi berdasarkan jabatan dan hak akses proyek atau pesanan. Empat jabatan yang berinteraksi langsung dengan sistem adalah Direktur Utama, Direktur Wilayah, Staf Administrasi, serta Staf Sales dan Marketing. Pelanggan dan vendor tidak memperoleh akses langsung; dokumen dari pihak eksternal dimasukkan oleh pengguna internal yang berwenang.

Implementasi menggunakan **Odoo 17 Community** dengan lima modul kustom dan **PostgreSQL 16**, dijalankan melalui Docker Compose. Pemilihan edisi Community memungkinkan implementasi tanpa biaya langganan Odoo Enterprise. Sistem juga menyediakan pengarsipan, pembatasan penghapusan permanen, dan perlindungan retensi dokumen keuangan atau impor selama 10 tahun.

### Modul Sistem

| Modul | Isi | Kebutuhan | Bergantung pada |
|---|---|---|---|
| `hizwell_base` | Proyek, pesanan, grup jabatan, hak akses per proyek/pesanan, kelas gabungan revisi dokumen | FR-02 | `base`, `mail`, `contacts` |
| `hizwell_dokumen` | Unggah dan pencarian dokumen PDF, penamaan baku, arsip, hapus permanen, retensi 10 tahun | FR-01, QR-01, CR-02 | `hizwell_base` |
| `hizwell_penawaran` | Templat penawaran dengan persetujuan Direktur Wilayah, dokumen penawaran | FR-03, FR-09 | `hizwell_base` |
| `hizwell_po_surat` | Dokumen PO dan surat dari templat baku, PDF, revisi | FR-04, FR-05 | `hizwell_base` |
| `hizwell_status` | Daftar periksa tender, status dokumen pesanan, laporan kelengkapan | FR-06, FR-07, FR-08 | `hizwell_base`, `hizwell_dokumen` |

Semua menu ada di aplikasi **Dokumen Hizwell**. Rincian modul dokumen ada di [`custom_addons/hizwell_dokumen/README.md`](custom_addons/hizwell_dokumen/README.md).


## 3. Cara Menjalankan Sistem

### 3.1 Prasyarat

- Docker dan Docker Compose (Docker Desktop untuk Windows/macOS).
- Git, apabila memperoleh repository melalui `git clone`. Untuk distribusi ZIP, cukup ekstrak berkas.
- Python 3.11 bersifat opsional dan hanya diperlukan untuk lint atau pengembangan IDE, bukan untuk menjalankan aplikasi.

Jalankan seluruh perintah dari direktori utama repository yang memuat `docker-compose.yml`. Panduan menggunakan nama database `odoo_app` dan port `8069` sesuai `.env.example`; sesuaikan perintah dan URL apabila konfigurasi diubah.

> **Keterangan tangkapan layar:** Semua gambar berasal dari dokumen Milestone 5 dan menggunakan data contoh dokumentasi. Dokumen sumber tidak memuat tangkapan layar terminal untuk konfigurasi Docker, instalasi modul, atau pembuatan akun. Untuk langkah tersebut, hasil yang diharapkan dijelaskan secara tekstual, tanpa membuat bukti visual baru. Tampilan aplikasi setelah berhasil dijalankan diperlihatkan menggunakan gambar asli pada langkah berikutnya.

### Langkah 1 — Menyiapkan konfigurasi lingkungan

Salin `.env.example` menjadi `.env`.

```bash
cp .env.example .env
```

Pada Windows Command Prompt:

```cmd
copy .env.example .env
```

Buka `.env` dan ganti nilai `POSTGRES_PASSWORD` dengan kata sandi database lokal yang dipilih. Pertahankan `POSTGRES_USER=odoo`, `ODOO_DB_NAME=odoo_app`, dan `ODOO_PORT=8069` apabila ingin mengikuti konfigurasi contoh.

**Hasil yang diharapkan:** Berkas `.env` tersedia di direktori utama dan memuat keempat variabel lingkungan. Berkas ini bersifat lokal dan tidak boleh diunggah ke repository. Tangkapan layar terminal tidak tersedia pada dokumen sumber.

### Langkah 2 — Menjalankan layanan Docker

```bash
docker compose up -d
docker compose ps
```

Tunggu proses inisialisasi pertama selesai. Layanan `db` menggunakan PostgreSQL 16 dan layanan `web` menggunakan Odoo 17.

**Hasil yang diharapkan:** Layanan `db` dan `web` berjalan; database mencapai status sehat. Buka [http://localhost:8069](http://localhost:8069) untuk melihat halaman login Odoo. Gambar di bawah menunjukkan tampilan halaman login yang didokumentasikan, bukan hasil eksekusi perintah Docker.

![Halaman login Odoo dengan kolom Email dan Password](docs/readme/screenshots/m5-gambar-1-13-login.png)

*Sumber: Milestone 5, Gambar 1.13 (tangkapan layar hlm. 18).*

### Langkah 3 — Memasang lima modul Hizwell

Setelah halaman login awal tersedia, instal kelima modul berikut dalam database aplikasi. Odoo mengurutkan instalasi berdasarkan dependensi modul.

```bash
docker compose run --rm web odoo -d odoo_app --without-demo=all --stop-after-init -i hizwell_base,hizwell_dokumen,hizwell_penawaran,hizwell_po_surat,hizwell_status
docker compose restart web
```

**Hasil yang diharapkan:** Proses instalasi berakhir tanpa galat. Setelah layanan dimulai ulang, aplikasi **Dokumen Hizwell** dapat dibuka oleh pengguna yang memiliki grup jabatan Hizwell. Gambar berikut merupakan contoh pemilihan aplikasi setelah login; tangkapan layar keluaran instalasi terminal tidak tersedia pada dokumen sumber.

![Aplikasi Dokumen Hizwell pada menu aplikasi Odoo](docs/readme/screenshots/m5-gambar-1-15-menu-aplikasi.png)

*Sumber: Milestone 5, Gambar 1.15 (tangkapan layar hlm. 19).*

### Langkah 4 — Menyiapkan akun pengujian setiap jabatan

Pada database lokal yang baru, akun administrator awal adalah `admin` / `admin`, sebagaimana tercantum pada README awal. Ubah kata sandi administrator setelah masuk. Instalasi `hizwell_base` memberikan grup Direktur Utama kepada administrator bawaan.

Repository yang disertakan tidak menyediakan dump database atau akun operasional siap pakai untuk keempat jabatan. Ikuti prosedur pembuatan akun uji di [bagian kredensial](#4-kredensial-dan-hak-akses-pengguna) sebelum melakukan pengujian setiap jabatan.

**Hasil yang diharapkan:** Empat akun uji dapat digunakan untuk login; setiap akun memperoleh grup sesuai jabatannya. Tidak tersedia tangkapan layar pembuatan akun uji pada dokumen sumber. Contoh layar login dan menu aplikasi ditunjukkan pada Langkah 2–3.

### Langkah 5 — Masuk dan membuka aplikasi

1. Buka [http://localhost:8069](http://localhost:8069), masukkan login dan kata sandi akun uji pada kolom **Email** dan **Password**, lalu klik **Log in**.

![Contoh pengisian kredensial dan tombol Log in](docs/readme/screenshots/m5-gambar-1-13-login.png)

*Sumber: Milestone 5, Gambar 1.13 (tangkapan layar hlm. 18).*

2. Buka ikon menu aplikasi di kiri atas, kemudian pilih **Dokumen Hizwell**.

![Contoh pemilihan menu Dokumen Hizwell setelah login](docs/readme/screenshots/m5-gambar-1-15-menu-aplikasi.png)

*Sumber: Milestone 5, Gambar 1.15 (tangkapan layar hlm. 19).*

**Hasil yang diharapkan:** Pengguna dapat membuka aplikasi dengan menu sesuai jabatan. Gunakan logout sebelum mencoba akun jabatan lainnya, atau gunakan sesi peramban yang terpisah. Nama akun pada gambar merupakan contoh dokumentasi dan dapat berbeda dari akun pengujian lokal.

## 4. Kredensial dan Hak Akses Pengguna

### 4.1 Akun pengujian lokal

**Kredensial berikut merupakan konfigurasi akun uji baru**, bukan kredensial perusahaan atau akun yang sudah tersedia di ZIP. Akun dibuat secara eksplisit melalui prosedur di bawah agar asisten dapat menguji seluruh jabatan pada database lokal.

| Jabatan | Login akun uji | Kata sandi lokal |
| --- | --- | --- |
| Direktur Utama | `demo.dirut` | `HizwellDemo-2026!` |
| Direktur Wilayah | `demo.dirwil` | `HizwellDemo-2026!` |
| Staf Administrasi | `demo.administrasi` | `HizwellDemo-2026!` |
| Staf Sales dan Marketing | `demo.sales` | `HizwellDemo-2026!` |

> Gunakan hanya pada instalasi evaluasi lokal dengan data contoh. Jangan membuat akun ini pada database produksi atau menggunakan kata sandi contoh untuk akun perusahaan.

Setelah kelima modul terpasang, buka Odoo shell:

```bash
docker compose run --rm web odoo shell -d odoo_app --no-http
```

Tempel blok Python berikut pada prompt shell Odoo (bukan pada terminal sistem operasi). ID grup mengacu langsung pada `custom_addons/hizwell_base/security/security.xml`. Mekanisme pembuatan akun mengikuti pola `res.users` pada pengujian repository. Akun yang sudah ada tidak ditimpa; jika terjadi benturan nama login, gunakan database evaluasi yang bersih.

```python
exec("""
roles = [
    ('demo.dirut', 'Direktur Utama', 'group_direktur_utama'),
    ('demo.dirwil', 'Direktur Wilayah', 'group_direktur_wilayah'),
    ('demo.administrasi', 'Staf Administrasi', 'group_staf_administrasi'),
    ('demo.sales', 'Staf Sales dan Marketing', 'group_staf_sales'),
]
Users = env['res.users'].sudo().with_context(no_reset_password=True)
for login, name, group in roles:
    if Users.search([('login', '=', login)], limit=1):
        raise ValueError('Login sudah ada: ' + login)
for login, name, group in roles:
    Users.create({
        'name': name + ' (Uji Lokal)',
        'login': login,
        'email': login + '@example.com',
        'password': 'HizwellDemo-2026!',
        'groups_id': [(6, 0, [env.ref('hizwell_base.' + group).id])],
    })
env.cr.commit()
print('Empat akun uji berhasil dibuat.')
""")
```

Setelah pesan keberhasilan muncul, ketik `exit()` dan kembali ke halaman login. Alternatif pembuatan akun secara manual: masuk sebagai administrator bawaan, buka **Settings > Users**, buat pengguna internal, berikan salah satu grup jabatan Hizwell yang sesuai, dan tetapkan kata sandi akun.

**Hasil yang diharapkan:** Setiap akun dapat masuk dan menjalankan fungsi sesuai jabatan. Prosedur pembuatan akun ini ditambahkan untuk kebutuhan evaluasi; belum merupakan bukti pengujian langsung. Kata sandi yang ada dalam gambar Milestone 5 tidak dapat diketahui karena disamarkan.

### 4.2 Hak Akses Jabatan

Hak membaca dan mengubah data mengikuti **hak akses per proyek atau pesanan** (Melihat atau Mengubah), yang hanya diatur oleh Direktur Utama. Pembuat proyek atau pesanan otomatis mendapat akses Mengubah.

| Grup | Ringkasan hak |
|---|---|
| Staf Sales dan Marketing | Membuat proyek, menyusun dokumen penawaran dan daftar periksa tender |
| Staf Administrasi | Membuat pesanan, surat, dan templat penawaran; memperbarui status dokumen pesanan; memulihkan data yang diarsipkan |
| Direktur Wilayah | Menyetujui templat penawaran dan revisi penawaran yang sudah dikirim; memverifikasi daftar periksa tender |
| Direktur Utama | Melihat dan mengubah semua data, mengatur hak akses dan konfigurasi, membuat PO, satu-satunya yang dapat menghapus permanen |

Sesuai QR-01: selain Direktur Utama hanya dapat mengarsipkan, bukan menghapus. Dokumen keuangan/impor (Invoice, Packing List, Bill of Lading, PIB, BST, Tagihan) hanya-lihat bagi selain Direktur Utama dan tidak dapat dihapus selama masa retensi 10 tahun (CR-02).

### 4.3 Menyiapkan data dan akses untuk pengujian

Pada database baru, gunakan akun Direktur Utama untuk membuat kontak contoh melalui **Dokumen Hizwell > Konfigurasi > Pelanggan dan Vendor**. Buat proyek dan pesanan contoh melalui **Proyek dan Pesanan** (proyek juga dapat dibuat oleh Staf Sales dan Marketing, sedangkan pesanan dapat dibuat oleh Staf Administrasi).

Selanjutnya, sebagai Direktur Utama, buka **Konfigurasi > Hak Akses Dokumen > New**. Pilih akun pengguna, pilih tepat satu proyek atau satu pesanan, tentukan tingkat **Melihat** atau **Mengubah**, lalu klik **Save**. Untuk skenario kolaborasi pengujian, berikan akses Mengubah pada proyek atau pesanan contoh kepada jabatan yang perlu memproses data tersebut; pengaturan akses tidak menggantikan pembatasan fungsi berdasarkan jabatan.

**Hasil yang diharapkan:** Aturan hak akses tersimpan dan dapat dilihat pada daftar atau tab Hak Akses proyek/pesanan.

![Pengisian aturan hak akses akun pengguna](docs/readme/screenshots/m5-gambar-1-25-hak-akses.png)

*Sumber: Milestone 5, Gambar 1.25 (tangkapan layar hlm. 25).*

![Hak akses tersimpan pada tab Hak Akses proyek](docs/readme/screenshots/m5-gambar-1-26-hak-akses-tersimpan.png)

*Sumber: Milestone 5, Gambar 1.26 (tangkapan layar hlm. 26).*

## 5. Panduan Pengujian Fitur

Berikut skenario ringkas untuk mencoba fungsi utama setiap jabatan setelah akun, data contoh, dan hak akses tersedia. Seluruh tangkapan layar adalah bukti implementasi yang diambil dari Milestone 5, bukan hasil pengujian ulang pada database baru. Isi dan nomor dokumen dapat berbeda.

<details>
<summary><strong>Staf Administrasi — Mengajukan templat penawaran (F-11)</strong></summary>

**Langkah 1.** Buka **Penawaran Tender > Templat Penawaran > New**, isi nama, kop surat, pembuka, ketentuan, penutup, serta penandatangan; simpan dan klik **Ajukan ke Direktur Wilayah**.

**Hasil yang diharapkan:** Data isian templat tersimpan dan dapat diajukan.

![Data isian templat tersimpan dan dapat diajukan.](docs/readme/screenshots/m5-gambar-1-57-isian-templat.png)

*Sumber: Milestone 5, Gambar 1.57 (tangkapan layar hlm. 46).*

**Langkah 2.** Periksa status templat setelah diajukan.

**Hasil yang diharapkan:** Status berubah menjadi Menunggu Persetujuan.

![Status berubah menjadi Menunggu Persetujuan.](docs/readme/screenshots/m5-gambar-1-58-templat-menunggu.png)

*Sumber: Milestone 5, Gambar 1.58 (tangkapan layar hlm. 47).*

</details>

<details>
<summary><strong>Direktur Wilayah — Menyetujui templat penawaran (F-11)</strong></summary>

**Langkah 1.** Buka templat yang diajukan, masukkan catatan bila diperlukan, lalu klik **Setujui**. Jika perlu perbaikan, pilih **Minta Revisi** dan isi catatan.

**Hasil yang diharapkan:** Tombol keputusan tersedia bagi Direktur Wilayah.

![Tombol keputusan tersedia bagi Direktur Wilayah.](docs/readme/screenshots/m5-gambar-1-59-persetujuan-templat.png)

*Sumber: Milestone 5, Gambar 1.59 (tangkapan layar hlm. 47).*

**Langkah 2.** Periksa hasil persetujuan.

**Hasil yang diharapkan:** Templat berstatus Disetujui; nama penyetuju dan tanggal tercatat.

![Templat berstatus Disetujui; nama penyetuju dan tanggal tercatat.](docs/readme/screenshots/m5-gambar-1-60-templat-disetujui.png)

*Sumber: Milestone 5, Gambar 1.60 (tangkapan layar hlm. 48).*

</details>

<details>
<summary><strong>Staf Sales dan Marketing — Menerbitkan penawaran (F-05)</strong></summary>

**Langkah 1.** Buka **Penawaran Tender > Penawaran > New**. Pilih proyek dan templat yang telah disetujui, isi tanggal serta daftar barang, lalu simpan.

**Hasil yang diharapkan:** Data isian penawaran tersimpan.

![Data isian penawaran tersimpan.](docs/readme/screenshots/m5-gambar-1-29-isian-penawaran.png)

*Sumber: Milestone 5, Gambar 1.29 (tangkapan layar hlm. 28).*

**Langkah 2.** Klik **Terbitkan**, kemudian **Unduh PDF**.

**Hasil yang diharapkan:** Status Terbit, nomor penawaran terisi dan PDF dapat diunduh.

![Status Terbit, nomor penawaran terisi dan PDF dapat diunduh.](docs/readme/screenshots/m5-gambar-1-30-penawaran-terbit.png)

*Sumber: Milestone 5, Gambar 1.30 (tangkapan layar hlm. 29).*

**Langkah 3.** Buka PDF yang diunduh.

**Hasil yang diharapkan:** Dokumen penawaran memuat data isian dan total harga sesuai templat.

![Dokumen penawaran memuat data isian dan total harga sesuai templat.](docs/readme/screenshots/m5-gambar-1-31-pdf-penawaran.png)

*Sumber: Milestone 5, Gambar 1.31 (tangkapan layar hlm. 30).*

</details>

<details>
<summary><strong>Direktur Utama — Menerbitkan purchase order (F-06)</strong></summary>

**Langkah 1.** Buka **PO dan Surat > Purchase Order > New**. Pilih pesanan dan vendor, lengkapi alamat, tanggal, Incoterm, uang muka, dan daftar barang, lalu simpan.

**Hasil yang diharapkan:** Data isian PO tersimpan.

![Data isian PO tersimpan.](docs/readme/screenshots/m5-gambar-1-38-isian-po.png)

*Sumber: Milestone 5, Gambar 1.38 (tangkapan layar hlm. 34).*

**Langkah 2.** Klik **Terbitkan**, lalu **Unduh PDF**.

**Hasil yang diharapkan:** Status Terbit, nomor PO dan berkas PDF terbentuk.

![Status Terbit, nomor PO dan berkas PDF terbentuk.](docs/readme/screenshots/m5-gambar-1-39-po-terbit.png)

*Sumber: Milestone 5, Gambar 1.39 (tangkapan layar hlm. 35).*

**Langkah 3.** Buka PDF hasil penerbitan.

**Hasil yang diharapkan:** PDF PO menampilkan informasi pesanan, total harga dan uang muka.

![PDF PO menampilkan informasi pesanan, total harga dan uang muka.](docs/readme/screenshots/m5-gambar-1-40-pdf-po.png)

*Sumber: Milestone 5, Gambar 1.40 (tangkapan layar hlm. 36).*

</details>

<details>
<summary><strong>Staf Administrasi — Menerbitkan surat (F-07)</strong></summary>

**Langkah 1.** Buka **PO dan Surat > Surat > New**. Pilih proyek dan penerima, isi alamat, tanggal, perihal dan isi surat, lalu simpan.

**Hasil yang diharapkan:** Data isian surat tersimpan.

![Data isian surat tersimpan.](docs/readme/screenshots/m5-gambar-1-43-isian-surat.png)

*Sumber: Milestone 5, Gambar 1.43 (tangkapan layar hlm. 38).*

**Langkah 2.** Klik **Terbitkan**.

**Hasil yang diharapkan:** Status Terbit, nomor surat dan PDF terbentuk.

![Status Terbit, nomor surat dan PDF terbentuk.](docs/readme/screenshots/m5-gambar-1-44-surat-terbit.png)

*Sumber: Milestone 5, Gambar 1.44 (tangkapan layar hlm. 38).*

**Langkah 3.** Periksa PDF surat.

**Hasil yang diharapkan:** Surat menggunakan format baku perusahaan.

![Surat menggunakan format baku perusahaan.](docs/readme/screenshots/m5-gambar-1-45-pdf-surat.png)

*Sumber: Milestone 5, Gambar 1.45 (tangkapan layar hlm. 39).*

</details>

<details>
<summary><strong>Staf Administrasi — Menyimpan dan mencari dokumen (F-02 dan F-03)</strong></summary>

**Langkah 1.** Buka **Dokumen > New**.

**Hasil yang diharapkan:** Form dokumen baru tersedia.

![Form dokumen baru tersedia.](docs/readme/screenshots/m5-gambar-1-16-dokumen-baru.png)

*Sumber: Milestone 5, Gambar 1.16 (tangkapan layar hlm. 20).*

**Langkah 2.** Isi nama dokumen, pilih proyek atau pesanan, jenis dokumen, lalu unggah berkas PDF.

**Hasil yang diharapkan:** Form berisi data dan berkas yang dipilih.

![Form berisi data dan berkas yang dipilih.](docs/readme/screenshots/m5-gambar-1-17-form-dokumen.png)

*Sumber: Milestone 5, Gambar 1.17 (tangkapan layar hlm. 21).*

**Langkah 3.** Klik ikon simpan.

**Hasil yang diharapkan:** Nama berkas baku terbentuk dan nama asli tercatat.

![Nama berkas baku terbentuk dan nama asli tercatat.](docs/readme/screenshots/m5-gambar-1-18-dokumen-tersimpan.png)

*Sumber: Milestone 5, Gambar 1.18 (tangkapan layar hlm. 21).*

**Langkah 4.** Kembali ke daftar Dokumen, masukkan kata kunci, lalu tekan Enter.

**Hasil yang diharapkan:** Daftar menampilkan dokumen yang cocok dan dapat diakses.

![Daftar menampilkan dokumen yang cocok dan dapat diakses.](docs/readme/screenshots/m5-gambar-1-22-pencarian.png)

*Sumber: Milestone 5, Gambar 1.22 (tangkapan layar hlm. 24).*

</details>

<details>
<summary><strong>Staf Sales dan Marketing / Direktur Wilayah — Daftar periksa tender (F-08)</strong></summary>

**Langkah 1.** Sebagai Staf Sales dan Marketing, buka **Status Dokumen > Daftar Periksa Tender > New**. Pilih proyek, isi Dokumen Wajib, centang yang tersedia dan simpan.

**Hasil yang diharapkan:** Jumlah dokumen yang belum tersedia ditampilkan.

![Jumlah dokumen yang belum tersedia ditampilkan.](docs/readme/screenshots/m5-gambar-1-47-isian-daftar-periksa.png)

*Sumber: Milestone 5, Gambar 1.47 (tangkapan layar hlm. 40).*

**Langkah 2.** Sebagai Direktur Wilayah, buka daftar periksa dan klik **Verifikasi**.

**Hasil yang diharapkan:** Status Diverifikasi serta nama dan tanggal verifikasi tercatat.

![Status Diverifikasi serta nama dan tanggal verifikasi tercatat.](docs/readme/screenshots/m5-gambar-1-49-daftar-periksa-diverifikasi.png)

*Sumber: Milestone 5, Gambar 1.49 (tangkapan layar hlm. 41).*

</details>

<details>
<summary><strong>Staf Administrasi — Memperbarui status dokumen pesanan (F-09)</strong></summary>

**Langkah 1.** Buka **Proyek dan Pesanan > Pesanan**, pilih pesanan yang sudah disimpan dan buka tab **Status Dokumen**.

**Hasil yang diharapkan:** Enam jenis status tersedia; status awal Belum Ada untuk pesanan baru.

![Enam jenis status tersedia; status awal Belum Ada untuk pesanan baru.](docs/readme/screenshots/m5-gambar-1-51-status-awal.png)

*Sumber: Milestone 5, Gambar 1.51 (tangkapan layar hlm. 43).*

**Langkah 2.** Ubah status dokumen yang sudah diterima atau diterbitkan dan simpan.

**Hasil yang diharapkan:** Status dan tanggal pembaruan berubah.

![Status dan tanggal pembaruan berubah.](docs/readme/screenshots/m5-gambar-1-52-status-diperbarui.png)

*Sumber: Milestone 5, Gambar 1.52 (tangkapan layar hlm. 43).*

</details>

<details>
<summary><strong>Direktur Utama / Direktur Wilayah — Melihat laporan kelengkapan (F-10)</strong></summary>

**Langkah 1.** Buka **Status Dokumen > Laporan Status Dokumen**.

**Hasil yang diharapkan:** Rekap kelengkapan tampil; pesanan yang belum lengkap ditandai merah.

![Rekap kelengkapan tampil; pesanan yang belum lengkap ditandai merah.](docs/readme/screenshots/m5-gambar-1-54-laporan-status.png)

*Sumber: Milestone 5, Gambar 1.54 (tangkapan layar hlm. 45).*

</details>

<details>
<summary><strong>Direktur Utama — Penghapusan permanen dokumen (F-12)</strong></summary>

**Langkah 1.** Pada dokumen contoh yang boleh dihapus, buka tindakan Hapus Permanen. Jangan konfirmasi apabila ingin mempertahankan data uji.

**Hasil yang diharapkan:** Dialog penghapusan mewajibkan alasan; dokumen yang masih dalam retensi tidak dapat dihapus.

![Dialog penghapusan mewajibkan alasan; dokumen yang masih dalam retensi tidak dapat dihapus.](docs/readme/screenshots/m5-gambar-1-12-hapus-permanen.png)

*Sumber: Milestone 5, Gambar 1.12 (tangkapan layar hlm. 17).*

</details>

## 6. Referensi Teknis dan Pemeliharaan

### Tes

Jalankan tes kelima modul pada database terpisah:

```bash
docker compose run --rm web odoo -d odoo_test --without-demo=all --stop-after-init --test-enable \
  -i hizwell_base,hizwell_dokumen,hizwell_penawaran,hizwell_po_surat,hizwell_status \
  --test-tags /hizwell_base,/hizwell_dokumen,/hizwell_penawaran,/hizwell_po_surat,/hizwell_status
```

Ringkasan terdapat pada baris terakhir log. Contoh format ringkasan pada README awal: `0 failed, 0 error(s) of 84 tests` (bukan hasil pengujian ulang pada revisi README ini). Untuk menjalankan ulang pada `odoo_test` yang sama, ganti `-i` dengan `-u`, atau pakai nama database baru agar mulai bersih.

### Perintah harian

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

### Backup dan restore (cadangan bulanan, QR-01)

Skrip di `scripts/` mencadangkan database dan filestore (berkas PDF) ke `dump/`, yang tidak di-commit. Untuk memenuhi QR-01, jalankan backup **setiap bulan** dan simpan hasilnya di luar server. Penjadwalan otomatis belum disediakan.

| Keperluan | Linux/Mac/WSL | Windows (Command Prompt) |
|---|---|---|
| Backup | `./scripts/export_db.sh` | `scripts\export_db.cmd` |
| Restore cadangan terbaru | `./scripts/import_db.sh` | `scripts\import_db.cmd` |
| Restore berkas tertentu | `./scripts/import_db.sh dump/odoo_backup_<waktu>.dump` | `scripts\import_db.cmd dump\odoo_backup_<waktu>.dump` |

- Hasil backup: `dump/odoo_backup_<YYYYMMDD_HHMMSS>.dump` dan `..._filestore.tar.gz`.
- Restore **menimpa** database `ODOO_DB_NAME`. Jika restore gagal, skrip berhenti dengan kode error dan `web` dibiarkan mati.
- Pulihkan ke nama database yang sama dengan saat backup, karena filestore Odoo disimpan per nama database.

### Data: XML untuk tim, dump untuk pribadi

- Data referensi bersama (mis. jenis dokumen) ditulis sebagai **XML** di modul agar bisa di-review dan sama di setiap mesin. Contoh: `custom_addons/hizwell_dokumen/data/jenis_dokumen_data.xml`.
- Dump database hanya untuk cadangan atau memindahkan state, bukan untuk berbagi data tim.

### Struktur folder

| Path | Isi |
|---|---|
| `custom_addons/` | Lima modul `hizwell_*` (di-mount ke `/mnt/extras-addons`) |
| `config/odoo.conf` | Konfigurasi Odoo untuk development |
| `config/odoo.prod.conf.example` | Contoh konfigurasi deployment (tidak dipakai compose) |
| `dump/` | Hasil backup (di-ignore git) |
| `docs/readme/screenshots/` | Tangkapan layar asli Milestone 5 untuk README |
| `scripts/` | Skrip backup/restore (`.sh` dan `.cmd`) |
| `.env.example` | Contoh variabel lingkungan; salin ke `.env` |

### IDE dan lint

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

### Troubleshooting

- **Port 8069 terpakai**: ubah `ODOO_PORT` di `.env`, lalu `docker compose up -d`.
- **Docker belum menyala**: jalankan Docker Desktop atau daemon dulu.
- **`variable is missing a value`**: `.env` belum dibuat atau belum diisi.
- **Skrip `.sh` error `Permission denied` atau `\r`**: jalankan `chmod +x scripts/*.sh`; pastikan file memakai LF (`.gitattributes` sudah mengaturnya, clone ulang bila perlu).
- **Windows**: gunakan skrip `.cmd` dari Command Prompt, atau jalankan `.sh` di WSL.
- **Menu Dokumen Hizwell tidak muncul**: pastikan modul sudah terpasang dan pengguna punya salah satu grup jabatan Hizwell. Bila modul belum muncul di Apps, aktifkan Developer Mode lalu **Apps > Update Apps List**.
- **Gagal mengirim catatan atau menyetujui (`configure the sender's email address`)**: isi email pada akun pengguna.

### Keamanan: development vs deployment

Konfigurasi di repository ini untuk development lokal: kredensial dari `.env`, database tidak membuka port ke host, dan `admin_passwd` (master password database manager) sengaja tidak diset. Untuk deployment, mulai dari `config/odoo.prod.conf.example` (set `admin_passwd`, `list_db = False`, `proxy_mode`, worker, batas memori) dan jangan memakai `--dev`.

## 7. Kesimpulan dan Saran

Sistem Pengelolaan Dokumen dan Templat Tender Terpusat telah diimplementasikan sebagai aplikasi berbasis Odoo Community yang mendukung penyimpanan dan pencarian dokumen, pembuatan dokumen dari templat, pengelolaan hak akses, serta pemantauan kelengkapan dokumen tender dan pengadaan. Fitur yang didokumentasikan pada Milestone 5 memberikan dasar bagi perusahaan untuk menata dokumen secara lebih konsisten dan terpusat. Manfaat operasional aktual tetap perlu dievaluasi melalui penggunaan sistem pada proses bisnis perusahaan.

Untuk penerapan lebih lanjut, perusahaan disarankan menetapkan SOP pengelolaan dokumen dan hak akses berdasarkan jabatan, melaksanakan pelatihan pengguna, serta melakukan pencadangan database dan filestore secara berkala. Konfigurasi keamanan produksi perlu diterapkan sebelum sistem digunakan untuk data operasional. Pengujian penerimaan pengguna dan evaluasi berkala disarankan untuk memastikan sistem tetap sesuai dengan kebutuhan perusahaan.

## 8. Sumber Dokumentasi

- Milestone 1 — Analisis Kondisi Perusahaan PT Hizwell Sejahtera Indonesia (identitas kelompok, profil dan proses bisnis perusahaan).
- Milestone 2 — Analisis Solusi Sistem Informasi PT Hizwell Sejahtera Indonesia (solusi terpilih dan kebutuhan perusahaan, khususnya Bab III).
- Milestone 3 — Spesifikasi Kebutuhan Sistem Informasi PT Hizwell Sejahtera Indonesia (Bab I, hlm. 5–7, dan Bab II: kebutuhan sistem serta peran pengguna).
- Milestone 4 — Perancangan Sistem Informasi (rancangan fungsi, aktor, dan skenario pengujian).
- Milestone 5 — Implementasi Sistem Informasi (hlm. 6–52: fitur dan langkah penggunaan; hlm. 57–62: hasil implementasi). Seluruh tangkapan layar README diambil dari dokumen ini; nomor gambar dan halaman dicantumkan pada masing-masing gambar.
- Repository implementasi — README awal, `.env.example`, `docker-compose.yml`, `config/`, `scripts/`, serta kode dan pengujian di `custom_addons/`, terutama `hizwell_base/security/security.xml` dan `hizwell_dokumen/tests/common.py`.
