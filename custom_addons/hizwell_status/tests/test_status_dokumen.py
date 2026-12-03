from datetime import date

from odoo import fields
from odoo.exceptions import AccessError
from odoo.tests.common import tagged

from ..models.status_dokumen import JENIS_DOKUMEN
from .common import HizwellStatusCommon


@tagged("post_install", "-at_install")
class TestStatusDokumen(HizwellStatusCommon):
    """FR-07: status dokumen pesanan, dan record rule-nya."""

    def test_enam_jenis_dibuat_otomatis(self):
        status = self.pesanan.status_ids
        self.assertEqual(len(status), 6)
        self.assertEqual(set(status.mapped("jenis_dokumen")), {j for j, __ in JENIS_DOKUMEN})
        self.assertEqual(set(status.mapped("status")), {"belum_ada"})

    def test_buat_status_idempoten(self):
        self.pesanan._buat_status_dokumen()
        self.assertEqual(len(self.pesanan.status_ids), 6)

    def test_tanggal_pembaruan_berubah_saat_status_diubah(self):
        self._akses(self.admin, "ubah", pesanan=self.pesanan)
        po = self._status(self.pesanan, "po")
        lama = date(2026, 1, 15)
        po.write({"tanggal_pembaruan": lama})
        self.assertEqual(po.tanggal_pembaruan, lama)

        po.with_user(self.admin).write({"status": "sudah_diterima"})
        self.assertEqual(po.status, "sudah_diterima")
        self.assertEqual(po.tanggal_pembaruan, fields.Date.context_today(po))

    def test_tanggal_tetap_bila_status_tidak_diubah(self):
        po = self._status(self.pesanan, "po")
        lama = date(2026, 1, 15)
        po.write({"tanggal_pembaruan": lama})
        po.write({"jenis_dokumen": "po"})
        self.assertEqual(po.tanggal_pembaruan, lama)

    def test_tanpa_hak_akses_tidak_melihat_status(self):
        Status = self.env["hizwell.status.dokumen"].with_user(self.sales)
        self.assertFalse(Status.search([("pesanan_id", "=", self.pesanan.id)]))
        with self.assertRaises(AccessError):
            self.pesanan.status_ids.with_user(self.sales).read(["status"])

    def test_akses_lihat_tidak_bisa_mengubah_status(self):
        self._akses(self.admin, "lihat", pesanan=self.pesanan)
        Status = self.env["hizwell.status.dokumen"].with_user(self.admin)
        self.assertEqual(len(Status.search([("pesanan_id", "=", self.pesanan.id)])), 6)
        with self.assertRaises(AccessError):
            self._status(self.pesanan, "po").with_user(self.admin).write({"status": "sudah_diterima"})

    def test_direktur_utama_melihat_semua_status(self):
        Status = self.env["hizwell.status.dokumen"].with_user(self.dirut)
        self.assertEqual(len(Status.search([("pesanan_id", "=", self.pesanan.id)])), 6)
