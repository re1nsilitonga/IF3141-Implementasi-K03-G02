import base64

from odoo import fields
from odoo.tests.common import TransactionCase


class HizwellDokumenCommon(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        ref = cls.env.ref
        Users = cls.env["res.users"].with_context(no_reset_password=True)

        def user(login, group):
            # email wajib: message_post dan tracking menolak penulis tanpa email
            return Users.create({
                "name": login, "login": login, "email": f"{login}@example.com",
                "groups_id": [(6, 0, [ref(group).id])],
            })

        cls.sales = user("d_sales", "hizwell_base.group_staf_sales")
        cls.admin = user("d_admin", "hizwell_base.group_staf_administrasi")
        cls.dirwil = user("d_dirwil", "hizwell_base.group_direktur_wilayah")
        cls.dirut = user("d_dirut", "hizwell_base.group_direktur_utama")
        cls.kai = cls.env["res.partner"].create({"name": "PT KAI", "is_company": True})
        cls.proyek = cls.env["hizwell.proyek"].create({"name": "Tender A", "pelanggan_id": cls.kai.id})
        cls.pesanan = cls.env["hizwell.pesanan"].create({"proyek_id": cls.proyek.id, "pelanggan_id": cls.kai.id})
        cls.tender = ref("hizwell_dokumen.jenis_tender")
        cls.oa = ref("hizwell_dokumen.jenis_oa")
        cls.proforma = ref("hizwell_dokumen.jenis_proforma")
        cls.invoice = ref("hizwell_dokumen.jenis_invoice")
        cls.pdf = base64.b64encode(b"%PDF-1.4\n%%EOF")

    def _akses(self, user, tingkat, proyek=None, pesanan=None):
        return self.env["hizwell.hak.akses"].create({
            "user_id": user.id,
            "proyek_id": proyek and proyek.id,
            "pesanan_id": pesanan and pesanan.id,
            "tingkat_akses": tingkat,
        })

    def _dok_proyek(self, user=None, **extra):
        vals = {"name": "Dokumen Tender", "nama_berkas_asli": "Dokumen Tender Final.pdf", "berkas": self.pdf,
                "jenis_dokumen_id": self.tender.id, "proyek_id": self.proyek.id, **extra}
        return self.env["hizwell.dokumen"].with_user(user or self.dirut).create(vals)

    def _dok_pesanan(self, jenis, user=None, **extra):
        vals = {"name": jenis.name, "nama_berkas_asli": f"{jenis.name} vendor.pdf", "berkas": self.pdf,
                "jenis_dokumen_id": jenis.id, "pesanan_id": self.pesanan.id, **extra}
        return self.env["hizwell.dokumen"].with_user(user or self.dirut).create(vals)

    def _hapus_permanen(self, dok, alasan="Salah unggah", user=None):
        wizard = self.env["hizwell.dokumen.hapus.wizard"].with_user(user or self.dirut).create(
            {"dokumen_id": dok.id, "alasan": alasan})
        return wizard.action_hapus()

    def _ubah_tanggal_unggah(self, dok, tanggal):
        self.env.cr.execute("UPDATE hizwell_dokumen SET create_date = %s WHERE id = %s", (tanggal, dok.id))
        dok.invalidate_recordset(["create_date", "batas_retensi"])

    def _flush_tracking(self):
        # Pesan tracking dibuat saat precommit; jalankan agar bisa diperiksa di tes
        self.env.flush_all()
        self.env.cr.precommit.run()
        self.env.invalidate_all()  # message_ids bisa masih ter-cache dari pesan "created"

    def _hari_ini(self):
        return fields.Date.context_today(self.env["hizwell.dokumen"]).strftime("%Y%m%d")
