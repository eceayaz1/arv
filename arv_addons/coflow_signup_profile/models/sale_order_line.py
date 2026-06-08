from odoo import api, models


class SaleOrderLine(models.Model):
    _inherit = "sale.order.line"

    def _get_coflow_pricing_context(self):
        self.ensure_one()
        partner = self.order_id.partner_id.commercial_partner_id
        if not partner:
            return {
                "coflow_partner": False,
                "coflow_account_type": "particulier",
            }
        return {
            "coflow_partner": partner.id,
            "coflow_account_type": partner._get_coflow_pricing_segment(),
        }

    @api.depends("product_id", "product_uom", "product_uom_qty")
    def _compute_pricelist_item_id(self):
        for line in self:
            if not line.product_id or line.display_type or not line.order_id.pricelist_id or not line.order_id.partner_id:
                line.pricelist_item_id = False
            else:
                line.pricelist_item_id = line.order_id.pricelist_id.with_context(
                    **line._get_coflow_pricing_context(),
                )._get_product_rule(
                    line.product_id,
                    quantity=line.product_uom_qty or 1.0,
                    uom=line.product_uom,
                    date=line._get_order_date(),
                )

    def _get_pricelist_price(self):
        self.ensure_one()
        self.product_id.ensure_one()
        return self.pricelist_item_id.with_context(**self._get_coflow_pricing_context())._compute_price(
            product=self.product_id.with_context(**self._get_product_price_context()),
            quantity=self.product_uom_qty or 1.0,
            uom=self.product_uom,
            date=self._get_order_date(),
            currency=self.currency_id,
        )

    def _get_pricelist_price_before_discount(self):
        self.ensure_one()
        self.product_id.ensure_one()
        return self.pricelist_item_id.with_context(
            **self._get_coflow_pricing_context(),
        )._compute_price_before_discount(
            product=self.product_id.with_context(**self._get_product_price_context()),
            quantity=self.product_uom_qty or 1.0,
            uom=self.product_uom,
            date=self._get_order_date(),
            currency=self.currency_id,
        )
