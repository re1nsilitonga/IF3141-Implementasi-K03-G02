from odoo.tests.common import tagged

from .common import HizwellStatusCommon

SEMUA = ["po", "oa", "proforma_invoice", "dokumen_impor", "bst", "tagihan"]


@tagged("post_install", "-at_install")
class TestLaporanStatus(HizwellStatusCommon):
    """FR-08: laporan status kelengkapan dokumen per pesanan."""

    def test_pesanan_baru_belum_lengkap_semua(self):
        self.assertEqual(self.pesanan.jumlah_belum_lengkap, 6)
        self.assertEqual(self.pesanan.dokumen_belum_lengkap,
                         "PO, OA, Proforma Invoice, Dokumen Impor, BST, Tagihan")

    def test_sebagian_lengkap(self):
        self._set_status(self.pesanan, {"po": "sudah_diterima", "oa": "sudah_diterima", "bst": "sudah_diterbitkan"})
        self.assertEqual(self.pesanan.jumlah_belum_lengkap, 3)
        self.assertEqual(self.pesanan.dokumen_belum_lengkap, "Proforma Invoice, Dokumen Impor, Tagihan")

    def test_lengkap(self):
        self._set_status(self.pesanan, {j: "sudah_diterima" for j in SEMUA})
        self.assertEqual(self.pesanan.jumlah_belum_lengkap, 0)
        self.assertEqual(self.pesanan.dokumen_belum_lengkap, "Lengkap")

    def test_kembali_belum_ada_dihitung_lagi(self):
        self._set_status(self.pesanan, {j: "sudah_diterima" for j in SEMUA})
        self._set_status(self.pesanan, {"tagihan": "belum_ada"})
        self.assertEqual(self.pesanan.jumlah_belum_lengkap, 1)
        self.assertEqual(self.pesanan.dokumen_belum_lengkap, "Tagihan")

    def test_jumlah_tersimpan_dapat_dicari(self):
        # jumlah_belum_lengkap disimpan (store) agar laporan bisa diurutkan dan difilter
        lengkap = self.env["hizwell.pesanan"].create({"pelanggan_id": self.kai.id})
        self._set_status(lengkap, {j: "sudah_diterbitkan" for j in SEMUA})
        Pesanan = self.env["hizwell.pesanan"]
        belum = Pesanan.search([("jumlah_belum_lengkap", ">", 0)])
        self.assertIn(self.pesanan, belum)
        self.assertNotIn(lengkap, belum)
        urut = Pesanan.search([("id", "in", (self.pesanan | lengkap).ids)], order="jumlah_belum_lengkap desc")
        self.assertEqual(urut.ids, [self.pesanan.id, lengkap.id])

    def test_laporan_mengikuti_hak_akses(self):
        Pesanan = self.env["hizwell.pesanan"]
        self.assertNotIn(self.pesanan, Pesanan.with_user(self.sales).search([]))
        self.assertIn(self.pesanan, Pesanan.with_user(self.dirut).search([]))
        self._akses(self.dirwil, "lihat", pesanan=self.pesanan)
        laporan = Pesanan.with_user(self.dirwil).search([("id", "=", self.pesanan.id)])
        self.assertEqual(laporan.jumlah_belum_lengkap, 6)
        self.assertEqual(laporan.dokumen_belum_lengkap,
                         "PO, OA, Proforma Invoice, Dokumen Impor, BST, Tagihan")
