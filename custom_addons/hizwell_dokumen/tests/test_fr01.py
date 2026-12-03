from odoo.exceptions import AccessError, ValidationError
from odoo.tests.common import tagged

from .common import HizwellDokumenCommon


@tagged("post_install", "-at_install")
class TestFr01(HizwellDokumenCommon):
    """FR-01: menyimpan dan mencari dokumen."""

    def test_simpan_pdf_dan_tolak_non_pdf(self):
        dok = self._dok_proyek()
        self.assertTrue(dok.berkas)
        self.assertEqual(dok.nama_berkas_asli, "Dokumen Tender Final.pdf")
        with self.assertRaises(ValidationError):
            self._dok_proyek(nama_berkas_asli="spesifikasi.docx")

    def test_penamaan_baku(self):
        kode = self.proyek.kode.replace("/", "-")
        dok = self._dok_proyek()
        self.assertEqual(dok.nama_berkas, f"{kode}_Dokumen-Tender_{self._hari_ini()}.pdf")
        oa = self._dok_pesanan(self.proforma)
        nomor = self.pesanan.name.replace("/", "-")
        self.assertEqual(oa.nama_berkas, f"{nomor}_Proforma-Invoice_{self._hari_ini()}.pdf")
        self.assertEqual(oa.nama_berkas_asli, "Proforma Invoice vendor.pdf")

    def test_penamaan_bentrok_diberi_akhiran(self):
        dasar = f"{self.proyek.kode.replace('/', '-')}_Dokumen-Tender_{self._hari_ini()}"
        d1, d2 = self._dok_proyek(), self._dok_proyek()
        d1.action_archive()
        d3 = self._dok_proyek()  # dokumen yang diarsipkan tetap dihitung
        self.assertEqual([d1.nama_berkas, d2.nama_berkas, d3.nama_berkas],
                         [f"{dasar}.pdf", f"{dasar}_2.pdf", f"{dasar}_3.pdf"])
        # dalam satu create batch juga unik
        batch = self.env["hizwell.dokumen"].with_user(self.dirut).create([
            {"name": "A", "nama_berkas_asli": "a.pdf", "berkas": self.pdf,
             "jenis_dokumen_id": self.tender.id, "proyek_id": self.proyek.id},
            {"name": "B", "nama_berkas_asli": "b.pdf", "berkas": self.pdf,
             "jenis_dokumen_id": self.tender.id, "proyek_id": self.proyek.id},
        ])
        self.assertEqual(batch.mapped("nama_berkas"), [f"{dasar}_4.pdf", f"{dasar}_5.pdf"])
        # induk lain tidak bentrok
        lain = self.env["hizwell.proyek"].create({"name": "Tender B", "pelanggan_id": self.kai.id})
        dok_lain = self._dok_proyek(proyek_id=lain.id)
        self.assertFalse(dok_lain.nama_berkas.endswith("_2.pdf"))

    def test_ganti_jenis_membentuk_ulang_nama(self):
        dok = self._dok_pesanan(self.oa)
        dok.write({"jenis_dokumen_id": self.proforma.id})
        self.assertIn("_Proforma-Invoice_", dok.nama_berkas)

    def test_kompatibel_pemanggil_lama(self):
        dok = self.env["hizwell.dokumen"].with_user(self.dirut).create({
            "name": "Lama", "nama_berkas": "lama.pdf", "berkas": self.pdf,
            "jenis_dokumen_id": self.tender.id, "proyek_id": self.proyek.id,
        })
        self.assertEqual(dok.nama_berkas_asli, "lama.pdf")
        self.assertTrue(dok.nama_berkas.endswith(f"_{self._hari_ini()}.pdf"))

    def test_satu_induk_dan_jenis_sesuai_lingkup(self):
        with self.assertRaises(ValidationError):
            self._dok_proyek(proyek_id=False)
        with self.assertRaises(ValidationError):
            self._dok_proyek(pesanan_id=self.pesanan.id)
        with self.assertRaises(ValidationError):
            self._dok_proyek(jenis_dokumen_id=self.oa.id)
        with self.assertRaises(ValidationError):
            self._dok_pesanan(self.tender)

    def test_pencarian(self):
        Dok = self.env["hizwell.dokumen"].with_user(self.dirut)
        dok = self._dok_proyek()
        oa = self._dok_pesanan(self.oa)
        self.assertIn(dok, Dok.search([("nama_berkas_asli", "ilike", "tender final")]))
        self.assertIn(dok, Dok.search([("nama_berkas", "ilike", self.proyek.kode.replace("/", "-"))]))
        self.assertIn(dok, Dok.search([("proyek_id.kode", "=", self.proyek.kode)]))
        self.assertIn(oa, Dok.search([("pesanan_id.name", "=", self.pesanan.name)]))
        self.assertNotIn(oa, Dok.search([("jenis_dokumen_id", "=", self.tender.id)]))

    def test_akses_mengikuti_induk(self):
        dok = self._dok_proyek()
        with self.assertRaises(AccessError):
            dok.with_user(self.sales).read(["name"])
        self._akses(self.sales, "lihat", proyek=self.proyek)
        self.assertEqual(dok.with_user(self.sales).name, "Dokumen Tender")
        with self.assertRaises(AccessError):
            dok.with_user(self.sales).write({"name": "Ubah tanpa izin"})
        with self.assertRaises(AccessError):
            self._dok_proyek(user=self.sales)
