from odoo import api, fields, models


class ProductPackaging(models.Model):
    _inherit = 'product.packaging'

    packaging_uom_id = fields.Many2one(
        'uom.uom',
        string='Birim',
        help="Bu paket seviyesinin birimi (Adet, Kutu, Doos, Pallet vb.).",
    )
    packaging_qty = fields.Float(
        string='Miktar',
        digits='Product Unit of Measure',
        default=0.0,
    )

    @api.onchange('packaging_qty', 'packaging_uom_id')
    def _onchange_packaging_fields(self):
        self._sync_base_qty()

    def _sync_base_qty(self):
        for rec in self:
            if not rec.packaging_qty:
                continue
            uom = rec.packaging_uom_id
            product_uom = rec.product_uom_id
            if uom and product_uom and uom != product_uom and uom.category_id == product_uom.category_id:
                rec.qty = uom._compute_quantity(
                    rec.packaging_qty, product_uom, raise_if_failure=False
                )
            else:
                rec.qty = rec.packaging_qty

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        records._sync_base_qty()
        return records

    def write(self, vals):
        result = super().write(vals)
        if 'packaging_qty' in vals or 'packaging_uom_id' in vals:
            self._sync_base_qty()
        return result
