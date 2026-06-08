from odoo import models


class IrUiView(models.Model):
    _inherit = "ir.ui.view"

    def _register_hook(self):
        res = super()._register_hook()
        legacy_view_data = self.env["ir.model.data"].sudo().search([
            ("module", "=", "coflow_signup_profile"),
            ("name", "=", "product_template_form_view_coflow_account_prices"),
            ("model", "=", "ir.ui.view"),
        ], limit=1)
        if legacy_view_data and legacy_view_data.res_id:
            self.browse(legacy_view_data.res_id).with_context(active_test=False).sudo().write({
                "active": False,
            })
        return res
