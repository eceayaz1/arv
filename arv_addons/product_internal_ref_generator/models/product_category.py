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
from odoo import api, fields, models
from odoo.exceptions import ValidationError


class ProductCategory(models.Model):
    _inherit = 'product.category'

    category_code = fields.Char(
        string='Category Code',
        size=2,
        help='2-digit code used in product internal reference generation (e.g. 24).',
    )
    internal_ref_prefix = fields.Char(
        string='Internal Reference Prefix',
        size=10,
        help='Prefix used when generating product internal references.',
    )

    @api.constrains('category_code')
    def _check_category_code(self):
        for rec in self:
            if not rec.category_code:
                continue
            code = rec.category_code.strip()
            if len(code) != 2 or not code.isdigit():
                raise ValidationError('Category Code must be exactly 2 digits (e.g. 24).')
