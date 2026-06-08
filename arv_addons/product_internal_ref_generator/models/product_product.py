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
from odoo.tools.safe_eval import safe_eval

from .internal_ref_helpers import build_internal_ref, ensure_brand_required, should_skip_auto_internal_ref


class ProductProduct(models.Model):
    """ Class for products to generate the internal reference """
    _inherit = 'product.product'

    @api.model_create_multi
    def create(self, vals_list):
        """ Supering the create function, generating the internal reference """
        res = super().create(vals_list)
        auto_generate_internal_ref = str(self.env['ir.config_parameter'].sudo().get_param(
            'product_internal_ref_generator.auto_generate_internal_ref'
        )).lower() in ('1', 'true', 'yes', 'on')
        if auto_generate_internal_ref:
            for rec in res:
                if rec.default_code or should_skip_auto_internal_ref(rec):
                    continue
                ensure_brand_required(rec)
                rec.default_code = build_internal_ref(rec)
        return res

    @api.model
    def _get_action_target_variants(self):
        """Resolve selected variants from different action contexts."""
        if self:
            return self
        active_ids = self.env.context.get('active_ids') or []
        if active_ids:
            return self.browse(active_ids)
        active_id = self.env.context.get('active_id')
        if active_id:
            return self.browse([active_id])
        active_domain = self.env.context.get('active_domain')
        if active_domain:
            if isinstance(active_domain, str):
                active_domain = safe_eval(active_domain, {'uid': self.env.uid})
            return self.search(active_domain)
        return self.browse()

    @api.model
    def action_generate_internal_ref_pro(self):
        """Generate internal reference for selected product variants."""
        products = self._get_action_target_variants()
        for rec in products:
            rec.default_code = build_internal_ref(rec)
        return self
