import re
from datetime import date

from odoo import _, api, fields, models
from odoo.exceptions import AccessError, UserError, ValidationError

GROUP_DIRUT = "hizwell_base.group_direktur_utama"
MASA_RETENSI_TAHUN = 10  # CR-02
CTX_HAPUS = "hizwell_hapus_permanen"  # hanya diisi wizard hapus permanen


def _bersihkan(teks):
    """Ganti '/' dan spasi dengan '-' untuk penamaan baku."""
    return re.sub(r"[/\s]+", "-", (teks or "").strip())


class HizwellDokumen(models.Model):
    _name = "hizwell.dokumen"
    _description = "Dokumen Tender dan Pengadaan"
    _inherit = ["mail.thread"]
    _order = "id desc"

    name = fields.Char(string="Nama Dokumen", required=True, tracking=True)
    jenis_dokumen_id = fields.Many2one(
        "hizwell.jenis.dokumen", string="Jenis Dokumen", required=True,
        ondelete="restrict", tracking=True,
    )
    # restrict: induk tidak boleh terhapus selama masih punya dokumen (QR-01)
    proyek_id = fields.Many2one("hizwell.proyek", string="Proyek", ondelete="restrict", index=True, tracking=True)
    pesanan_id = fields.Many2one("hizwell.pesanan", string="Pesanan", ondelete="restrict", index=True, tracking=True)
    berkas = fields.Binary(string="Berkas PDF", attachment=True, required=True)
    nama_berkas = fields.Char(string="Nama Berkas", readonly=True, copy=False, tracking=True,
                              help="Nama baku: <kode proyek/nomor pesanan>_<jenis>_<YYYYMMDD>.pdf")
    nama_berkas_asli = fields.Char(string="Nama Berkas Asli", tracking=True)
    active = fields.Boolean(string="Aktif", default=True, tracking=True)
    keuangan_impor = fields.Boolean(related="jenis_dokumen_id.keuangan_impor", store=True,
                                    string="Dokumen Keuangan/Impor")
    batas_retensi = fields.Date(string="Batas Retensi", compute="_compute_batas_retensi",
                                help="31 Desember tahun unggah + 10 tahun (CR-02)")

    _sql_constraints = [
        ("satu_induk", "CHECK ((proyek_id IS NOT NULL AND pesanan_id IS NULL) OR "
         "(proyek_id IS NULL AND pesanan_id IS NOT NULL))",
         "Dokumen harus memiliki tepat satu induk: proyek atau pesanan."),
    ]

    # ------------------------------------------------------------ validasi

    @api.constrains("proyek_id", "pesanan_id", "jenis_dokumen_id")
    def _check_induk_jenis(self):
        for rec in self:
            if bool(rec.proyek_id) == bool(rec.pesanan_id):
                raise ValidationError(_("Dokumen harus memiliki tepat satu induk."))
            lingkup = "proyek" if rec.proyek_id else "pesanan"
            if rec.jenis_dokumen_id.lingkup != lingkup:
                raise ValidationError(_("Jenis dokumen tidak sesuai dengan induknya."))

    @api.constrains("nama_berkas_asli")
    def _check_nama_berkas(self):
        for rec in self:
            if not (rec.nama_berkas_asli or "").lower().endswith(".pdf"):
                raise ValidationError(_("Berkas yang diunggah harus PDF."))

    @api.depends("create_date")
    def _compute_batas_retensi(self):
        for rec in self:
            if rec.create_date:
                tahun = fields.Date.context_today(rec, rec.create_date).year
                rec.batas_retensi = date(tahun + MASA_RETENSI_TAHUN, 12, 31)
            else:
                rec.batas_retensi = False

    def _dalam_masa_retensi(self):
        self.ensure_one()
        return bool(self.keuangan_impor and self.batas_retensi
                    and fields.Date.context_today(self) <= self.batas_retensi)

    # ------------------------------------------------------------ hak akses

    def _is_dirut(self):
        return self.env.user.has_group(GROUP_DIRUT)

    @api.model
    def _periksa_izin_induk(self, vals, mode="write", record=None):
        proyek_id = vals.get("proyek_id", record.proyek_id.id if record else False)
        pesanan_id = vals.get("pesanan_id", record.pesanan_id.id if record else False)
        if bool(proyek_id) == bool(pesanan_id):
            raise ValidationError(_("Pilih tepat satu induk dokumen."))
        induk = (self.env["hizwell.proyek"].browse(proyek_id) if proyek_id
                 else self.env["hizwell.pesanan"].browse(pesanan_id))
        induk.check_access_rights("read")
        induk.check_access_rule("read")
        if not self._is_dirut():
            # Hak mengunggah/mengubah dokumen mengikuti tingkat akses 'ubah'.
            induk.check_access_rights(mode)
            induk.check_access_rule(mode)
        return induk

    # ------------------------------------------------------------ penamaan baku

    @api.model
    def _nama_baku(self, induk, jenis, tanggal, terpakai=(), kecuali=None):
        kode = induk.kode if induk._name == "hizwell.proyek" else induk.name
        dasar = "_".join([_bersihkan(kode), _bersihkan(jenis.name), tanggal.strftime("%Y%m%d")])
        field_induk = "proyek_id" if induk._name == "hizwell.proyek" else "pesanan_id"
        # sudo + arsip ikut dihitung: nama harus unik dalam induk walau pengguna tidak melihat semuanya
        domain = [(field_induk, "=", induk.id), ("nama_berkas", "=like", dasar + "%")]
        if kecuali:
            domain.append(("id", "!=", kecuali.id))
        ada = set(self.sudo().with_context(active_test=False).search(domain).mapped("nama_berkas"))
        ada |= set(terpakai)
        nama, n = f"{dasar}.pdf", 1
        while nama in ada:
            n += 1
            nama = f"{dasar}_{n}.pdf"
        return nama

    # ------------------------------------------------------------ CRUD

    @api.model_create_multi
    def create(self, vals_list):
        tanggal = fields.Date.context_today(self)
        terpakai = []
        for vals in vals_list:
            induk = self._periksa_izin_induk(vals)
            # Kompatibel dengan pemanggil lama yang hanya mengisi nama_berkas
            vals.setdefault("nama_berkas_asli", vals.get("nama_berkas"))
            jenis = self.env["hizwell.jenis.dokumen"].browse(vals.get("jenis_dokumen_id"))
            if jenis:
                vals["nama_berkas"] = self._nama_baku(induk, jenis, tanggal, terpakai)
                terpakai.append(vals["nama_berkas"])
        return super().create(vals_list)

    def write(self, vals):
        if not self.env.su and not self._is_dirut() and any(rec.keuangan_impor for rec in self):
            # Ditegakkan juga oleh record rule; pesan ini agar alasannya jelas bagi pengguna.
            raise AccessError(_("Dokumen keuangan/impor hanya dapat dilihat. Hubungi Direktur Utama untuk perubahan."))
        for rec in self:
            # Cek induk lama dan baru agar perpindahan dokumen tidak membypass ACL.
            rec._periksa_izin_induk({}, record=rec)
            rec._periksa_izin_induk(vals, record=rec)
        res = super().write(vals)
        if {"proyek_id", "pesanan_id", "jenis_dokumen_id"} & set(vals):
            for rec in self:
                tanggal = fields.Date.context_today(rec, rec.create_date)
                nama = rec._nama_baku(rec.proyek_id or rec.pesanan_id, rec.jenis_dokumen_id, tanggal, kecuali=rec)
                if nama != rec.nama_berkas:
                    super(HizwellDokumen, rec).write({"nama_berkas": nama})
        return res

    def unlink(self):
        # Penghapusan permanen hanya lewat wizard (alasan, cek retensi, catatan di induk).
        if not self.env.context.get(CTX_HAPUS):
            raise UserError(_("Dokumen tidak dapat dihapus langsung. Arsipkan dokumen, "
                              "atau minta Direktur Utama memakai Hapus Permanen."))
        if not self._is_dirut():
            raise AccessError(_("Hanya Direktur Utama yang dapat menghapus dokumen secara permanen."))
        return super().unlink()

    def action_buka_wizard_hapus(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Hapus Permanen"),
            "res_model": "hizwell.dokumen.hapus.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {"default_dokumen_id": self.id},
        }


class HizwellProyekDokumen(models.Model):
    _inherit = "hizwell.proyek"

    dokumen_ids = fields.One2many("hizwell.dokumen", "proyek_id", string="Dokumen")
    jumlah_dokumen = fields.Integer(string="Jumlah Dokumen", compute="_compute_jumlah_dokumen")

    def _compute_jumlah_dokumen(self):
        for rec in self:
            rec.jumlah_dokumen = self.env["hizwell.dokumen"].search_count([("proyek_id", "=", rec.id)])

    def unlink(self):
        _tolak_hapus_induk_berdokumen(self, "proyek_id")
        return super().unlink()

    def action_lihat_dokumen(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window", "name": _("Dokumen Proyek"),
            "res_model": "hizwell.dokumen", "view_mode": "tree,form",
            "domain": [("proyek_id", "=", self.id)],
            "context": {"default_proyek_id": self.id, "default_pesanan_id": False},
        }


class HizwellPesananDokumen(models.Model):
    _inherit = "hizwell.pesanan"

    dokumen_ids = fields.One2many("hizwell.dokumen", "pesanan_id", string="Dokumen")
    jumlah_dokumen = fields.Integer(string="Jumlah Dokumen", compute="_compute_jumlah_dokumen")

    def _compute_jumlah_dokumen(self):
        for rec in self:
            rec.jumlah_dokumen = self.env["hizwell.dokumen"].search_count([("pesanan_id", "=", rec.id)])

    def unlink(self):
        _tolak_hapus_induk_berdokumen(self, "pesanan_id")
        return super().unlink()

    def action_lihat_dokumen(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window", "name": _("Dokumen Pesanan"),
            "res_model": "hizwell.dokumen", "view_mode": "tree,form",
            "domain": [("pesanan_id", "=", self.id)],
            "context": {"default_pesanan_id": self.id, "default_proyek_id": False},
        }


def _tolak_hapus_induk_berdokumen(induk, field_induk):
    """Induk yang masih punya dokumen (termasuk yang diarsipkan) tidak boleh dihapus,
    agar dokumen tidak ikut hilang tanpa wizard dan cek retensi."""
    Dokumen = induk.env["hizwell.dokumen"].sudo().with_context(active_test=False)
    if Dokumen.search_count([(field_induk, "in", induk.ids)]):
        raise UserError(_("Data ini masih memiliki dokumen. Hapus permanen dokumennya "
                          "lewat Hapus Permanen terlebih dahulu, atau arsipkan datanya."))
