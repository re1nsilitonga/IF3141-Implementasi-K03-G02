from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestRegresiM5View(TransactionCase):

    def test_view_tree_bawaan_pesanan(self):
        # Bug 2: view laporan (create="0") sempat menjadi view tree bawaan menu Pesanan
        view = self.env["hizwell.pesanan"].get_view(view_type="tree")
        self.assertEqual(view["id"], self.env.ref("hizwell_base.hizwell_pesanan_view_tree").id)
