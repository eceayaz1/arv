# -*- coding: utf-8 -*-
###############################################################################
#
#    Cybrosys Technologies Pvt. Ltd.
#
#    Copyright (C) 2025-TODAY Cybrosys Technologies(<https://www.cybrosys.com>)
#    Author: Ammu Raj (odoo@cybrosys.com)
#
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


class ProductTemplate(models.Model):
    """ Class for product template to generate internal reference """
    _inherit = 'product.template'

    @api.model_create_multi
    def create(self, vals_list):
        """ Supering the create function, generating the internal reference """
        res = super().create(vals_list)
        auto_generate_internal_ref = str(self.env['ir.config_parameter'].sudo().get_param(
            'product_internal_ref_generator.auto_generate_internal_ref'
        )).lower() in ('1', 'true', 'yes', 'on')
        if auto_generate_internal_ref:
            for rec in res:
                if should_skip_auto_internal_ref(rec):
                    continue
                if rec.product_variant_ids:
                    for variant in rec.product_variant_ids:
                        if variant.default_code or should_skip_auto_internal_ref(variant):
                            continue
                        ensure_brand_required(variant)
                        variant.default_code = build_internal_ref(variant)
                    continue
                if rec.default_code:
                    continue
                ensure_brand_required(rec)
                rec.default_code = build_internal_ref(rec)
        return res

    @api.model
    def _get_action_target_templates(self):
        """Resolve selected templates from different action contexts."""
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
    def action_generate_internal_ref(self):
        """Generate internal reference for selected templates and variants."""
        products = self._get_action_target_templates()
        for rec in products:
            if rec.product_variant_ids:
                for variant in rec.product_variant_ids:
                    variant.default_code = build_internal_ref(variant)
                continue
            rec.default_code = build_internal_ref(rec)
        return self
