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
from odoo import _


_TR_TRANSLATION_MAP = str.maketrans({
    'Ç': 'C',
    'Ş': 'S',
    'Ğ': 'G',
    'İ': 'I',
    'Ö': 'O',
    'Ü': 'U',
    'ç': 'C',
    'ş': 'S',
    'ğ': 'G',
    'ı': 'I',
    'i': 'I',
    'ö': 'O',
    'ü': 'U',
})

_BRAND_FIELD_CANDIDATES = (
    'brand_id',
    'product_brand_id',
    'brand',
    'product_brand',
    'brand_name',
    'x_brand',
    'x_brand_id',
)


def _extract_brand_name(record):
    """Return the first matching brand name from known brand fields."""
    for field_name in _BRAND_FIELD_CANDIDATES:
        if field_name not in record._fields:
            continue
        value = record[field_name]
        if not value:
            continue
        if hasattr(value, 'name') and value.name:
            return value.name
        if hasattr(value, 'display_name') and value.display_name:
            return value.display_name
        if isinstance(value, str):
            return value
    return ''


def _normalize_brand_2(brand_name):
    if not brand_name:
        return 'NB'
    normalized = brand_name.translate(_TR_TRANSLATION_MAP)
    normalized = ''.join(normalized.split()).upper()
    return normalized[:2] if normalized else 'NB'


def _get_category_prefix(record):
    prefix = ''
    if record.categ_id and 'internal_ref_prefix' in record.categ_id._fields:
        prefix = record.categ_id.internal_ref_prefix or ''
    prefix = prefix.strip().upper()[:10]
    return prefix or 'GEN'


def _get_brand_2(record):
    brand_name = _extract_brand_name(record)
    if not brand_name and record._name == 'product.product':
        brand_name = _extract_brand_name(record.product_tmpl_id)
    return _normalize_brand_2(brand_name)


def build_internal_ref(record):
    """Build the internal reference for product.template or product.product."""
    prefix = _get_category_prefix(record)
    brand_2 = _get_brand_2(record)
    key = f'{prefix}-{brand_2}'
    sequence_number = record.env['product.internal.ref.counter'].sudo().next_number(key)
    return _('%s-%s-%05d') % (prefix, brand_2, sequence_number)
