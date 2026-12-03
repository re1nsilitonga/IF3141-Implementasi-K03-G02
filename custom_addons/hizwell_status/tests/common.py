from odoo.tests.common import TransactionCase


class HizwellStatusCommon(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        ref = cls.env.ref
        Users = cls.env["res.users"].with_context(no_reset_password=True)

        def user(login, group):
            # email wajib: message_post (dipakai hizwell_base) menolak pengguna tanpa email
            return Users.create({
                "name": login, "login": login, "email": f"{login}@example.com",
                "groups_id": [(6, 0, [ref(group).id])],
            })

        cls.sales = user("s_sales", "hizwell_base.group_staf_sales")
        cls.admin = user("s_admin", "hizwell_base.group_staf_administrasi")
        cls.dirwil = user("s_dirwil", "hizwell_base.group_direktur_wilayah")
        cls.dirut = user("s_dirut", "hizwell_base.group_direktur_utama")
        Partner = cls.env["res.partner"]
        cls.kai = Partner.create({"name": "PT KAI", "is_company": True})
        cls.vendor = Partner.create({"name": "Vendor Asia Ltd", "is_company": True})
        cls.proyek = cls.env["hizwell.proyek"].create({"name": "Tender A", "pelanggan_id": cls.kai.id})
        cls.pesanan = cls.env["hizwell.pesanan"].create({
            "proyek_id": cls.proyek.id, "pelanggan_id": cls.kai.id, "vendor_id": cls.vendor.id,
        })

    def _akses(self, user, tingkat, proyek=None, pesanan=None):
        return self.env["hizwell.hak.akses"].create({
            "user_id": user.id,
            "proyek_id": proyek and proyek.id,
            "pesanan_id": pesanan and pesanan.id,
            "tingkat_akses": tingkat,
        })

    def _status(self, pesanan, jenis):
        return pesanan.status_ids.filtered(lambda s: s.jenis_dokumen == jenis)

    def _set_status(self, pesanan, nilai):
        """nilai: {jenis_dokumen: status}"""
        for jenis, status in nilai.items():
            self._status(pesanan, jenis).write({"status": status})
