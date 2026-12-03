from odoo import fields
from odoo.exceptions import AccessError, UserError
from odoo.tests.common import tagged

from .common import HizwellStatusCommon


@tagged("post_install", "-at_install")
class TestDaftarPeriksa(HizwellStatusCommon):
    """FR-06: daftar periksa kelengkapan dokumen tender."""

    def _daftar(self):
        return self.env["hizwell.daftar.periksa"].with_user(self.sales).create({
            "proyek_id": self.proyek.id,
            "baris_ids": [
                (0, 0, {"name": "Surat Penawaran", "tersedia": True}),
                (0, 0, {"name": "Jaminan Penawaran"}),
                (0, 0, {"name": "Dokumen Teknis"}),
            ],
        })

    def test_staf_sales_menyusun_daftar_periksa(self):
        self._akses(self.sales, "ubah", proyek=self.proyek)
        daftar = self._daftar()
        self.assertEqual(daftar.state, "draft")
        self.assertEqual(len(daftar.baris_ids), 3)
        self.assertEqual(daftar.jumlah_belum, 2)
        daftar.baris_ids.filtered(lambda b: b.name == "Jaminan Penawaran").with_user(self.sales).write(
            {"tersedia": True}
        )
        self.assertEqual(daftar.jumlah_belum, 1)
        self.assertEqual(self.proyek.daftar_periksa_count, 1)

    def test_menyusun_butuh_akses_ubah_proyek(self):
        self._akses(self.sales, "lihat", proyek=self.proyek)
        with self.assertRaises(AccessError):
            self._daftar()

    def test_verifikasi_hanya_direktur_wilayah(self):
        self._akses(self.sales, "ubah", proyek=self.proyek)
        self._akses(self.dirwil, "lihat", proyek=self.proyek)
        daftar = self._daftar()
        for bukan_dirwil in (self.sales, self.dirut):
            with self.assertRaises(AccessError):
                daftar.with_user(bukan_dirwil).action_verifikasi()
        self.assertEqual(daftar.state, "draft")

        daftar.with_user(self.dirwil).action_verifikasi()
        self.assertEqual(daftar.state, "diverifikasi")
        self.assertEqual(daftar.diverifikasi_oleh, self.dirwil)
        self.assertEqual(daftar.tanggal_verifikasi, fields.Date.context_today(daftar))

    def test_verifikasi_tanpa_dokumen_wajib_ditolak(self):
        self._akses(self.dirwil, "lihat", proyek=self.proyek)
        daftar = self.env["hizwell.daftar.periksa"].create({"proyek_id": self.proyek.id})
        with self.assertRaises(UserError):
            daftar.with_user(self.dirwil).action_verifikasi()
