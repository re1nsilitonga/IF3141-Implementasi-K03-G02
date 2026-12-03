# Hizwell Dokumen (FR-01)

Modul Odoo 17 Community untuk unggah dokumen PDF tender dan pesanan (FR-01), dengan arsip,
hapus permanen, dan retensi sesuai QR-01 dan CR-02.

## Penamaan baku

Setiap unggahan diberi nama baku otomatis:

```
<kode proyek atau nomor pesanan>_<nama jenis dokumen>_<YYYYMMDD tanggal unggah>.pdf
```

- Karakter `/` dan spasi diganti `-`, contoh `PRJ-2026-0001_Dokumen-Tender_20261204.pdf`.
- Bila nama sudah dipakai dalam induk yang sama (termasuk dokumen yang diarsipkan), diberi akhiran `_2`, `_3`, dan seterusnya.
- Nama berkas asli disimpan di kolom **Nama Berkas Asli** dan ikut dapat dicari.
- Nama baku dibentuk ulang bila jenis atau induk dokumen diubah; tanggalnya tetap tanggal unggah.
- Dokumen lama (sebelum versi 17.0.1.1.0) tetap memakai nama lamanya; nama itu disalin ke Nama Berkas Asli saat modul diperbarui.

## Arsip, hapus permanen, dan retensi (QR-01, CR-02)

- Pengguna dengan akses Mengubah mengarsipkan dokumen, bukan menghapusnya. Staf Administrasi dapat memulihkannya dari filter Diarsipkan. Perubahan tercatat di riwayat dokumen.
- Hapus permanen hanya oleh Direktur Utama melalui tombol **Hapus Permanen** (wizard dengan alasan wajib). Penghapusan dicatat di riwayat proyek atau pesanan induk: tanggal, nama berkas, pelaksana, dan alasan. Tombol Delete standar ditolak.
- Jenis dokumen bertanda **Dokumen Keuangan/Impor** (Invoice, Packing List, Bill of Lading, PIB, BST, Tagihan):
  - hanya-lihat bagi selain Direktur Utama setelah diunggah (tidak dapat diubah, diarsipkan, atau dihapus), ditegakkan oleh record rule;
  - tidak dapat dihapus permanen sampai batas retensi, yaitu 31 Desember tahun unggah + 10 tahun.
- Proyek atau pesanan yang masih memiliki dokumen (termasuk yang diarsipkan) tidak dapat dihapus.

## Instalasi

Salin folder `hizwell_dokumen` ke `custom_addons/` repository tim.

```bash
docker compose run --rm web odoo -d odoo_app -i hizwell_dokumen --stop-after-init
docker compose restart web
```

Update: `docker compose run --rm web odoo -d odoo_app -u hizwell_dokumen --stop-after-init`

Testing pada DB terpisah: `docker compose run --rm web odoo -d odoo_test -i hizwell_dokumen --test-enable --test-tags /hizwell_dokumen --stop-after-init`

## Batasan

- Belum ada mekanisme trash 30 hari, versioning, dan backup bulanan.
- Penanda keuangan/impor pada data jenis bawaan akan dipasang ulang saat modul diperbarui.
- Validasi PDF berbasis ekstensi nama berkas, bukan inspeksi isi file.
- Perlu uji instalasi dan HTTP `/web/content` di lingkungan Docker Odoo 17 yang berjalan sebelum produksi.
- Model konfigurasi jenis dokumen hanya dapat diubah Direktur Utama sesuai menu konfigurasi `hizwell_base`.
