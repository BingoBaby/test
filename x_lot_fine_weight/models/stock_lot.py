from odoo import api, fields, models
from odoo.exceptions import AccessError, ValidationError
from odoo.tools import float_compare

PURITY_GROUP = 'x_lot_fine_weight.group_purity_manager'


class StockLot(models.Model):
    _inherit = 'stock.lot'

    net_weight = fields.Float('Khối lượng tịnh (g)', digits=(16, 4), tracking=True)
    purity = fields.Float('Hàm lượng (%)', digits=(5, 2), tracking=True)
    fine_weight = fields.Float(
        'Khối lượng tinh (g)', digits=(16, 4),
        compute='_compute_fine_weight', store=True,
        help='Khối lượng tinh = Khối lượng tịnh × Hàm lượng ÷ 100',
    )
    can_edit_purity = fields.Boolean(compute='_compute_can_edit_purity')

    @api.depends('net_weight', 'purity')
    def _compute_fine_weight(self):
        for lot in self:
            lot.fine_weight = lot.net_weight * lot.purity / 100

    @api.depends_context('uid')
    def _compute_can_edit_purity(self):
        self.can_edit_purity = self.env.user.has_group(PURITY_GROUP)

    @api.constrains('net_weight', 'purity')
    def _check_net_weight_purity(self):
        for lot in self:
            if lot.net_weight < 0:
                raise ValidationError(
                    f"Lô {lot.name}: khối lượng tịnh không được âm ({lot.net_weight} g).")
            if not 0 <= lot.purity <= 100:
                raise ValidationError(
                    f"Lô {lot.name}: hàm lượng phải nằm trong khoảng 0–100 % ({lot.purity} %).")

    def _check_purity_access(self):
        # Chặn ở máy chủ, không chỉ ở giao diện: import, sửa hàng loạt, RPC đều đi qua create/write.
        if not self.env.su and not self.env.user.has_group(PURITY_GROUP):
            raise AccessError(
                "Chỉ người dùng thuộc nhóm “Quản lý hàm lượng” mới được nhập hoặc sửa hàm lượng.")

    @api.model_create_multi
    def create(self, vals_list):
        if any(vals.get('purity') for vals in vals_list):
            self._check_purity_access()
        return super().create(vals_list)

    def write(self, vals):
        if 'purity' in vals and any(
            float_compare(lot.purity, vals['purity'] or 0.0, precision_digits=2) for lot in self
        ):
            self._check_purity_access()
        return super().write(vals)
