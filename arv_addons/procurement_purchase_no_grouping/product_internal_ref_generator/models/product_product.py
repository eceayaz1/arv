# -*- coding: utf-8 -*-
###############################################################################
#
#    Cybrosys Technologies Pvt. Ltd.
#
#    Copyright (C) 2025-TODAY Cybrosys Technologies(<https://www.cybrosys.com>)
#    Author: Ammu Raj (odoo@cybrosys.com)
#17
#    You can modify it under the terms of the GNU LESSER
#    GENERAL PUBLIC LICENSE (LGPL v3), Version 3.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU LESSER GENERAL PUBLIC LICENSE (LGPL v3) for more details.
#
#    You should have received a copy of the GNU LESSER GENERAL PUBLIC LICENSE
#    (LGPL v3) along with this program.
#    If not, see <http://www.gnu.org/licenses/>.
#
###############################################################################
from odoo import api, models

from .internal_ref_helpers import build_internal_ref


class ProductProduct(models.Model):
    """ Class for products to generate the internal reference """
    _inherit = 'product.product'

    @api.model_create_multi
    def create(self, vals_list):
        """ Supering the create function, generating the internal reference """
        res = super().create(vals_list)
        auto_generate_internal_ref = self.env[
            'ir.config_parameter'].sudo().get_param(
            'product_internal_ref_generator.auto_generate_internal_ref')
        if auto_generate_internal_ref:
            for rec in res:
                if rec.default_code:
                    continue
                rec.default_code = build_internal_ref(rec)
        return res

    @api.model
    def action_generate_internal_ref_pro(self):
        """ Creating the internal reference """
        active_ids = self.env.context.get('active_ids')
        products = self.env['product.product'].browse(active_ids)
        for rec in products:
            if not rec.default_code:
                rec.default_code = build_internal_ref(rec)
        return self
