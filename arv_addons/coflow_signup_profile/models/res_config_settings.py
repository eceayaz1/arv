from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    coflow_particulier_pricelist_id = fields.Many2one(
        comodel_name="product.pricelist",
        related="website_id.coflow_particulier_pricelist_id",
        readonly=False,
        string="Particulier Pricelist",
    )
    coflow_zakelijk_pricelist_id = fields.Many2one(
        comodel_name="product.pricelist",
        related="website_id.coflow_zakelijk_pricelist_id",
        readonly=False,
        string="Zakelijk Pricelist",
    )
