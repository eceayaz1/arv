# -*- coding: utf-8 -*-

from odoo import fields, models


class Website(models.Model):
    _inherit = "website"

    arv_free_shipping_threshold_amount = fields.Monetary(
        string="Gratis verzenddrempel",
        currency_field="currency_id",
        help="Winkelwagen subtotaal vereist voor gratis verzending.",
        default=0.0,
    )

    @staticmethod
    def _get_product_sort_mapping():
        return [
            ('website_sequence asc', 'Aanbevolen'),
            ('create_date desc', 'Nieuw binnen'),
            ('name asc', 'Naam (A-Z)'),
            ('list_price asc', 'Prijs - laag naar hoog'),
            ('list_price desc', 'Prijs - hoog naar laag'),
        ]
