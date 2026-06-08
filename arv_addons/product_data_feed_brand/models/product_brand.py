from odoo import api, fields, models
from odoo.exceptions import ValidationError


class ProductBrand(models.Model):
    _inherit = "product.data.feed.brand"

    code = fields.Char(
        string="Code",
        size=2,
        required=True,
        help="2-letter uppercase unique brand code (e.g. NS).",
    )

    _sql_constraints = [
        ("product_data_feed_brand_code_uniq", "unique(code)", "Brand code must be unique."),
    ]

    @api.model
    def _normalize_code_in_vals(self, vals):
        vals = dict(vals)
        if "code" in vals and isinstance(vals["code"], str):
            vals["code"] = vals["code"].strip().upper()
        return vals

    @api.model_create_multi
    def create(self, vals_list):
        vals_list = [self._normalize_code_in_vals(vals) for vals in vals_list]
        return super().create(vals_list)

    def write(self, vals):
        vals = self._normalize_code_in_vals(vals)
        return super().write(vals)

    @api.constrains("code")
    def _check_code(self):
        for rec in self:
            code = (rec.code or "").strip()
            if len(code) != 2 or not code.isalpha() or code != code.upper():
                raise ValidationError("Brand code must be exactly 2 uppercase letters (A-Z).")
