from odoo.addons.base.models.ir_ui_view import get_view_arch_from_file
from odoo.modules.module import get_resource_path
from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestViewDevXml(TransactionCase):
    """docker-compose menjalankan Odoo dengan --dev=xml, yang membaca arch view langsung dari berkas.

    Odoo 17 gagal (TypeError) bila tidak ada teks sebelum elemen pertama di dalam
    <field name="arch">, mis. <field name="arch" type="xml"><tree>...; tes biasa tidak menangkapnya.
    """

    def test_arch_semua_view_hizwell_terbaca_dari_berkas(self):
        data = self.env["ir.model.data"].search([
            ("model", "=", "ir.ui.view"), ("module", "=like", "hizwell\_%")])
        self.assertTrue(data)
        for d in data:
            view = self.env["ir.ui.view"].browse(d.res_id)
            if not view.arch_fs:
                continue
            path = get_resource_path(*view.arch_fs.split("/"))
            with self.subTest(view=d.complete_name):
                arch = get_view_arch_from_file(path, d.complete_name)
                self.assertTrue(arch)
