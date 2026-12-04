from odoo.tests import Form
from odoo.tests.common import tagged

from .common import HizwellDokumenCommon


@tagged("post_install", "-at_install")
class TestRegresiM5(HizwellDokumenCommon):
    """Regresi bug yang ditemukan saat memotret layar M5."""

    def test_simpan_lewat_form_menyimpan_nama_berkas_asli(self):
        # Bug 1: nama_berkas_asli readonly di form. Tanpa force_save, nilainya tidak ikut dikirim
        # saat Save sehingga _check_nama_berkas menolak berkas PDF yang sah.
        with Form(self.env["hizwell.dokumen"].with_user(self.dirut)) as form:
            form.name = "Dokumen Tender"
            form.proyek_id = self.proyek
            form.jenis_dokumen_id = self.tender
            form.berkas = self.pdf
            # Widget binary di peramban mengisi field filename langsung, walaupun field itu readonly.
            form._values["nama_berkas_asli"] = "Dokumen Tender Final.pdf"
        dok = form.record
        self.assertTrue(dok.exists())
        self.assertEqual(dok.nama_berkas_asli, "Dokumen Tender Final.pdf")
        self.assertTrue(dok.berkas)

    def _cek_aksi_ke_induk(self, aksi, induk):
        self.assertEqual(aksi.get("type"), "ir.actions.act_window")
        self.assertEqual(aksi.get("res_model"), induk._name)
        self.assertEqual(aksi.get("res_id"), induk.id)
        self.assertEqual(aksi.get("view_mode"), "form")
        self.assertEqual(aksi.get("target"), "current")

    def test_hapus_permanen_kembali_ke_proyek(self):
        # Bug 3: act_window_close membuat form memuat ulang dokumen yang sudah terhapus
        aksi = self._hapus_permanen(self._dok_proyek())
        self._cek_aksi_ke_induk(aksi, self.proyek)

    def test_hapus_permanen_kembali_ke_pesanan(self):
        aksi = self._hapus_permanen(self._dok_pesanan(self.oa))
        self._cek_aksi_ke_induk(aksi, self.pesanan)
