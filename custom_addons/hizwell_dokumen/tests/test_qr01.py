from datetime import date

from odoo.exceptions import AccessError, UserError
from odoo.tests.common import tagged

from .common import HizwellDokumenCommon


@tagged("post_install", "-at_install")
class TestQr01(HizwellDokumenCommon):
    """QR-01 dan CR-02: arsip, hapus permanen, retensi, dokumen keuangan/impor."""

    def test_jenis_keuangan_impor_di_data(self):
        ref = self.env.ref
        keuangan = {"jenis_invoice", "jenis_packing", "jenis_bol", "jenis_pib", "jenis_bst", "jenis_tagihan"}
        for xmlid in keuangan:
            self.assertTrue(ref(f"hizwell_dokumen.{xmlid}").keuangan_impor, xmlid)
        for xmlid in ("jenis_tender", "jenis_oa", "jenis_proforma"):
            self.assertFalse(ref(f"hizwell_dokumen.{xmlid}").keuangan_impor, xmlid)
        self.assertEqual(ref("hizwell_dokumen.jenis_tagihan").lingkup, "pesanan")

    def test_arsip_dan_pulihkan_oleh_staf_administrasi(self):
        self._akses(self.admin, "ubah", pesanan=self.pesanan)
        dok = self._dok_pesanan(self.oa, user=self.admin).with_user(self.admin)
        self._flush_tracking()  # unggah dan arsip terjadi di transaksi terpisah
        dok.action_archive()
        self._flush_tracking()
        self.assertFalse(dok.active)
        Dok = self.env["hizwell.dokumen"].with_user(self.admin)
        self.assertNotIn(dok, Dok.search([("pesanan_id", "=", self.pesanan.id)]))
        self.assertIn(dok, Dok.with_context(active_test=False).search([("pesanan_id", "=", self.pesanan.id)]))
        dok.action_unarchive()
        self.assertTrue(dok.active)
        self._flush_tracking()
        # tracking_value_ids hanya terbaca grup Settings, maka dibaca dengan sudo
        jejak = dok.sudo().message_ids.tracking_value_ids.filtered(lambda t: t.field_id.name == "active")
        self.assertEqual(len(jejak), 2)

    def test_arsip_pesanan_tercatat(self):
        self._akses(self.admin, "ubah", pesanan=self.pesanan)
        self._flush_tracking()  # pembuatan pesanan di transaksi sebelumnya
        self.pesanan.with_user(self.admin).action_archive()
        self._flush_tracking()
        jejak = self.pesanan.sudo().message_ids.tracking_value_ids.filtered(lambda t: t.field_id.name == "active")
        self.assertEqual(len(jejak), 1)

    def test_hapus_langsung_ditolak(self):
        self._akses(self.admin, "ubah", pesanan=self.pesanan)
        dok = self._dok_pesanan(self.oa, user=self.admin)
        with self.assertRaises(UserError):
            dok.with_user(self.admin).unlink()
        with self.assertRaises(UserError):
            dok.with_user(self.dirut).unlink()  # Direktur Utama pun wajib lewat wizard
        with self.assertRaises(AccessError):
            dok.with_user(self.admin).with_context(hizwell_hapus_permanen=True).unlink()
        self.assertTrue(dok.exists())

    def test_wizard_hanya_direktur_utama(self):
        self._akses(self.admin, "ubah", pesanan=self.pesanan)
        dok = self._dok_pesanan(self.oa, user=self.admin)
        with self.assertRaises(AccessError):
            self._hapus_permanen(dok, user=self.admin)
        self.assertTrue(dok.exists())

    def test_wizard_wajib_alasan(self):
        dok = self._dok_pesanan(self.oa)
        with self.assertRaises(UserError):
            self._hapus_permanen(dok, alasan="   ")
        self.assertTrue(dok.exists())

    def test_hapus_permanen_dicatat_di_induk(self):
        dok = self._dok_proyek()
        nama = dok.nama_berkas
        self._hapus_permanen(dok, alasan="Berkas ganda")
        self.assertFalse(dok.exists())
        catatan = self.proyek.message_ids.filtered(lambda m: "dihapus permanen" in (m.body or ""))
        self.assertEqual(len(catatan), 1)
        for isi in (nama, "Dokumen Tender Final.pdf", "Berkas ganda", self.dirut.name, "Tanggal"):
            self.assertIn(isi, catatan.body)
        self.assertEqual(catatan.author_id, self.dirut.partner_id)

    def test_hapus_dokumen_diarsipkan(self):
        dok = self._dok_pesanan(self.oa)
        dok.action_archive()
        self._hapus_permanen(dok)
        self.assertFalse(dok.exists())
        self.assertTrue(self.pesanan.message_ids.filtered(lambda m: "dihapus permanen" in (m.body or "")))

    def test_batas_retensi(self):
        dok = self._dok_pesanan(self.invoice)
        self._ubah_tanggal_unggah(dok, "2026-03-10 08:00:00")
        self.assertEqual(dok.batas_retensi, date(2036, 12, 31))

    def test_retensi_menolak_hapus_keuangan_impor(self):
        dok = self._dok_pesanan(self.invoice)
        with self.assertRaises(UserError):
            self._hapus_permanen(dok)
        self.assertTrue(dok.exists())
        self.assertFalse(self.pesanan.message_ids.filtered(lambda m: "dihapus permanen" in (m.body or "")))

    def test_lewat_retensi_boleh_dihapus(self):
        dok = self._dok_pesanan(self.invoice)
        self._ubah_tanggal_unggah(dok, "2014-06-01 08:00:00")  # batas 31-12-2024
        self.assertEqual(dok.batas_retensi, date(2024, 12, 31))
        self._hapus_permanen(dok, alasan="Masa retensi berakhir")
        self.assertFalse(dok.exists())

    def test_retensi_tidak_berlaku_untuk_non_keuangan(self):
        dok = self._dok_pesanan(self.proforma)
        self.assertFalse(dok._dalam_masa_retensi())
        self._hapus_permanen(dok)
        self.assertFalse(dok.exists())

    def test_keuangan_impor_hanya_lihat_bagi_selain_dirut(self):
        self._akses(self.admin, "ubah", pesanan=self.pesanan)
        # Pilihan (e) 1: staf dengan akses Mengubah tetap boleh mengunggah
        dok = self._dok_pesanan(self.invoice, user=self.admin)
        sebagai_admin = dok.with_user(self.admin)
        self.assertEqual(sebagai_admin.name, "Invoice")
        with self.assertRaises(AccessError):
            sebagai_admin.write({"name": "Diubah"})
        with self.assertRaises(AccessError):
            sebagai_admin.action_archive()
        with self.assertRaises(UserError):
            sebagai_admin.unlink()
        # Ditegakkan oleh record rule, bukan hanya oleh kode atau view
        with self.assertRaises(AccessError):
            sebagai_admin.check_access_rule("write")
        # Direktur Utama tetap bisa
        dok.with_user(self.dirut).write({"name": "Invoice 01"})
        dok.with_user(self.dirut).action_archive()
        self.assertFalse(dok.active)

    def test_non_keuangan_tetap_bisa_diubah_staf(self):
        self._akses(self.admin, "ubah", pesanan=self.pesanan)
        dok = self._dok_pesanan(self.oa, user=self.admin)
        dok.with_user(self.admin).write({"name": "OA revisi"})
        self.assertEqual(dok.name, "OA revisi")

    def test_hapus_induk_berdokumen_ditolak(self):
        dok = self._dok_proyek()
        dok.action_archive()  # dokumen diarsipkan tetap melindungi induknya
        with self.assertRaises(UserError):
            self.proyek.with_user(self.dirut).unlink()
        self._dok_pesanan(self.invoice)
        with self.assertRaises(UserError):
            self.pesanan.with_user(self.dirut).unlink()
        self.assertTrue(self.proyek.exists() and self.pesanan.exists())

    def test_hapus_induk_tanpa_dokumen_oleh_dirut(self):
        pesanan = self.env["hizwell.pesanan"].create({"pelanggan_id": self.kai.id})
        pesanan.with_user(self.dirut).unlink()
        self.assertFalse(pesanan.exists())

    def test_selain_dirut_tidak_bisa_menghapus_induk(self):
        self._akses(self.admin, "ubah", pesanan=self.pesanan)
        with self.assertRaises(AccessError):
            self.pesanan.with_user(self.admin).unlink()
