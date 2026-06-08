# -*- coding: utf-8 -*-

from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    arv_free_shipping_threshold_amount = fields.Monetary(
        string="Gratis verzenddrempel",
        related="website_id.arv_free_shipping_threshold_amount",
        currency_field="currency_id",
        readonly=False,
    )
