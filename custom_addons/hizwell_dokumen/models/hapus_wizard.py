from markupsafe import Markup

from odoo import _, fields, models
from odoo.exceptions import AccessError, UserError

from .dokumen import CTX_HAPUS, GROUP_DIRUT


class HizwellDokumenHapusWizard(models.TransientModel):
    _name = "hizwell.dokumen.hapus.wizard"
    _description = "Wizard Hapus Permanen Dokumen"

    dokumen_id = fields.Many2one("hizwell.dokumen", string="Dokumen", required=True, ondelete="cascade")
    nama_berkas = fields.Char(related="dokumen_id.nama_berkas")
    batas_retensi = fields.Date(related="dokumen_id.batas_retensi")
    keuangan_impor = fields.Boolean(related="dokumen_id.keuangan_impor")
    alasan = fields.Text(string="Alasan Penghapusan", required=True)

    def action_hapus(self):
        self.ensure_one()
        if not self.env.user.has_group(GROUP_DIRUT):
            raise AccessError(_("Hanya Direktur Utama yang dapat menghapus dokumen secara permanen."))
        alasan = (self.alasan or "").strip()
        if not alasan:
            raise UserError(_("Alasan penghapusan wajib diisi."))
        dok = self.dokumen_id.with_context(active_test=False)
        if dok._dalam_masa_retensi():
            raise UserError(_(
                "Dokumen keuangan/impor %(nama)s masih dalam masa retensi sampai %(batas)s "
                "dan tidak dapat dihapus permanen.",
                nama=dok.nama_berkas, batas=fields.Date.to_string(dok.batas_retensi),
            ))
        induk = dok.proyek_id or dok.pesanan_id
        # Catatan QR-01 di riwayat induk: tanggal, nama berkas, pelaksana, alasan
        body = Markup(
            "<p>Dokumen dihapus permanen.</p><ul>"
            "<li>Tanggal: %s</li><li>Nama berkas: %s</li><li>Nama berkas asli: %s</li>"
            "<li>Jenis dokumen: %s</li><li>Pelaksana: %s</li><li>Alasan: %s</li></ul>"
        ) % (
            fields.Datetime.to_string(fields.Datetime.context_timestamp(self, fields.Datetime.now())),
            dok.nama_berkas or "", dok.nama_berkas_asli or "", dok.jenis_dokumen_id.name,
            self.env.user.name, alasan,
        )
        induk.message_post(body=body, author_id=self.env.user.partner_id.id)
        # Simpan referensi induk sebelum unlink, lalu kembali ke form induk agar klien tidak
        # memuat ulang dokumen yang sudah terhapus ("Can't fetch record(s)").
        induk_model, induk_id = induk._name, induk.id
        dok.with_context(**{CTX_HAPUS: True}).unlink()
        return {
            "type": "ir.actions.act_window",
            "res_model": induk_model,
            "res_id": induk_id,
            "view_mode": "form",
            "views": [(False, "form")],
            "target": "current",
        }
