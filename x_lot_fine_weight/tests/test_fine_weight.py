from odoo.exceptions import AccessError, ValidationError
from odoo.tests import TransactionCase, new_test_user, tagged


@tagged('post_install', '-at_install', 'x_lot_fine_weight')
class TestLotFineWeight(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.product = cls.env['product.product'].create({
            'name': 'Vàng 9999', 'is_storable': True, 'tracking': 'lot',
        })
        cls.purity_manager = new_test_user(
            cls.env, 'purity_manager', groups='x_lot_fine_weight.group_purity_manager')
        cls.stock_user = new_test_user(cls.env, 'stock_user', groups='stock.group_stock_user')

    def _create_lot(self, **vals):
        return self.env['stock.lot'].create({'product_id': self.product.id, **vals})

    def test_formula(self):
        lot = self._create_lot(net_weight=10.5, purity=99.99)
        self.assertAlmostEqual(lot.fine_weight, 10.499, places=4)  # 10.5 × 99.99 ÷ 100 = 10.49895 → 10.4990
        lot.write({'net_weight': 200, 'purity': 75})
        self.assertAlmostEqual(lot.fine_weight, 150.0, places=4)

    def test_purity_edges(self):
        self.assertEqual(self._create_lot(net_weight=123.4567, purity=0).fine_weight, 0.0)
        self.assertAlmostEqual(
            self._create_lot(net_weight=123.4567, purity=100).fine_weight, 123.4567, places=4)

    def test_invalid_values_blocked(self):
        for vals in ({'purity': -0.01}, {'purity': 100.01}, {'net_weight': -0.0001}):
            with self.subTest(vals=vals), self.assertRaises(ValidationError):
                self._create_lot(**vals)
        lot = self._create_lot(net_weight=10, purity=50)
        with self.assertRaises(ValidationError):
            lot.purity = 150
        with self.assertRaises(ValidationError):
            lot.net_weight = -1

    def test_purity_access(self):
        lot = self._create_lot(net_weight=10, purity=90)
        lot_as_user = lot.with_user(self.stock_user)
        # Người dùng kho: xem được, sửa khối lượng tịnh được, không sửa được hàm lượng
        self.assertEqual(lot_as_user.purity, 90)
        self.assertFalse(lot_as_user.can_edit_purity)
        lot_as_user.net_weight = 20
        self.assertAlmostEqual(lot.fine_weight, 18.0, places=4)
        with self.assertRaises(AccessError):
            lot_as_user.purity = 95
        with self.assertRaises(AccessError):
            self.env['stock.lot'].with_user(self.stock_user).create(
                {'product_id': self.product.id, 'purity': 95})
        # Người trong nhóm Quản lý hàm lượng: sửa được
        lot_as_manager = lot.with_user(self.purity_manager)
        self.assertTrue(lot_as_manager.can_edit_purity)
        lot_as_manager.purity = 95
        self.assertAlmostEqual(lot.fine_weight, 19.0, places=4)
