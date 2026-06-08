# -*- coding: utf-8 -*-
from odoo import models


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    def _get_grouped_lines_for_report(self):
        """
        Ardışık aynı ürün satırlarını bir gruba toplar.
        Döner:  list of dict
          {'type': 'product', 'lines': [line, ...]}
          {'type': 'special', 'line': line}   <- bölüm / not / combo
        """
        lines = list(self._get_order_lines_to_report())
        result = []
        i = 0
        while i < len(lines):
            line = lines[i]
            if line.display_type or line.product_type == 'combo':
                result.append({'type': 'special', 'line': line})
                i += 1
            else:
                group = [line]
                j = i + 1
                while j < len(lines):
                    nxt = lines[j]
                    if (not nxt.display_type
                            and nxt.product_type != 'combo'
                            and nxt.product_id.id == line.product_id.id):
                        group.append(nxt)
                        j += 1
                    else:
                        break
                result.append({'type': 'product', 'lines': group})
                i = j
        return result

    def _get_max_group_size(self):
        """Herhangi bir ürün grubunun maksimum satır sayısını döner (en az 1)."""
        groups = self._get_grouped_lines_for_report()
        sizes = [len(g['lines']) for g in groups if g.get('type') == 'product']
        return max(sizes) if sizes else 1
