from odoo import _, api, fields, models


class PricelistItem(models.Model):
    _inherit = "product.pricelist.item"

    coflow_account_type = fields.Selection(
        selection=[
            ("particulier", "Particulier"),
            ("eindgebruiker", "Eindgebruiker"),
            ("grootverbruiker", "Grootverbruiker"),
            ("wederverkoper", "Wederverkoper"),
        ],
        string="Account Type",
        help="Leave empty to apply this pricelist rule to all customers.",
    )

    @api.depends("applied_on", "categ_id", "product_tmpl_id", "product_id", "coflow_account_type")
    def _compute_name(self):
        super()._compute_name()
        labels = dict(self._fields["coflow_account_type"].selection)
        for item in self.filtered("coflow_account_type"):
            item.name = "%s [%s]" % (item.name, labels[item.coflow_account_type])

    def _get_coflow_account_type_to_match(self):
        account_type = self.env.context.get("coflow_account_type")
        if account_type:
            return account_type
        partner = self.env.context.get("coflow_partner")
        if partner:
            return self.env["res.partner"].browse(partner).commercial_partner_id._get_coflow_pricing_segment()
        return self.env.user.partner_id.commercial_partner_id._get_coflow_pricing_segment()

    @api.model
    def _get_coflow_account_type_candidates(self, account_type):
        if not account_type:
            return []
        if account_type in ("grootverbruiker", "wederverkoper"):
            return [account_type, "eindgebruiker"]
        return [account_type]

    def _is_applicable_for(self, product, qty_in_product_uom):
        self.ensure_one()
        if self.coflow_account_type:
            partner_account_type = self._get_coflow_account_type_to_match()
            if self.coflow_account_type not in self._get_coflow_account_type_candidates(partner_account_type):
                return False
        return super()._is_applicable_for(product, qty_in_product_uom)

    def _get_display_price_data(self, currency=None, date=False):
        self.ensure_one()
        if self.compute_price != "fixed":
            return False
        price_date = fields.Date.to_date(date) if date else fields.Date.context_today(self)
        target_currency = currency or self.currency_id
        bundle_price = self.fixed_price
        if self.currency_id != target_currency:
            bundle_price = self.currency_id._convert(
                bundle_price,
                target_currency,
                self.env.company,
                price_date,
            )
        qty = int(self.min_quantity) if float(self.min_quantity).is_integer() else self.min_quantity
        unit_price = bundle_price / self.min_quantity if self.min_quantity else bundle_price
        return {
            "qty": qty,
            "total_price": target_currency.round(bundle_price),
            "unit_price": target_currency.round(unit_price),
            "currency": target_currency,
            "mode": "bundle",
            "account_type": self.coflow_account_type,
        }

    def _get_coflow_bundle_total_price(self, currency=None, date=False):
        self.ensure_one()
        target_currency = currency or self.currency_id or self.env.company.currency_id
        price_date = fields.Date.to_date(date) if date else fields.Date.context_today(self)
        bundle_price = self.fixed_price
        if self.currency_id and self.currency_id != target_currency:
            bundle_price = self.currency_id._convert(
                bundle_price,
                target_currency,
                self.env.company,
                price_date,
            )
        return target_currency.round(bundle_price)

    def _get_coflow_exact_bundle_rule(self, product, quantity, uom, date):
        self.ensure_one()
        product.ensure_one()
        uom.ensure_one()

        product_uom = product.uom_id
        qty_in_product_uom = (
            uom._compute_quantity(quantity, product_uom, raise_if_failure=False)
            if uom != product_uom
            else quantity
        )
        if qty_in_product_uom <= 0 or not float(qty_in_product_uom).is_integer():
            return self.browse()

        exact_qty = int(qty_in_product_uom)
        rules = self.pricelist_id._get_applicable_rules(product, date, quantity=quantity, uom=uom)
        for rule in rules:
            if rule.compute_price != "fixed":
                continue
            if not float(rule.min_quantity).is_integer():
                continue
            if int(rule.min_quantity) != exact_qty:
                continue
            if not rule._is_applicable_for(product, exact_qty):
                continue
            return rule
        return self.browse()

    def _get_coflow_total_price(self, product, quantity, uom, date, currency=None):
        self.ensure_one()
        product.ensure_one()
        uom.ensure_one()

        product_uom = product.uom_id
        qty_in_product_uom = (
            uom._compute_quantity(quantity, product_uom, raise_if_failure=False)
            if uom != product_uom
            else quantity
        )
        if qty_in_product_uom <= 0 or not float(qty_in_product_uom).is_integer():
            return None

        total_qty = int(qty_in_product_uom)
        exact_rule = self._get_coflow_exact_bundle_rule(
            product, quantity, uom, date,
        )
        if exact_rule:
            return exact_rule._get_coflow_bundle_total_price(currency=currency, date=date)

        unit_rule = self._get_coflow_exact_bundle_rule(
            product, 1.0, uom, date,
        )
        if not unit_rule:
            return None
        unit_price = unit_rule._get_coflow_bundle_total_price(currency=currency, date=date)
        target_currency = currency or unit_rule.currency_id or self.env.company.currency_id
        return target_currency.round(unit_price * total_qty)

    def _compute_price(self, product, quantity, uom, date, currency=None):
        self and self.ensure_one()
        if self and self.compute_price == "fixed":
            total_price = self._get_coflow_total_price(
                product,
                quantity,
                uom,
                date,
                currency=currency,
            )
            if total_price is not None and quantity:
                return total_price / quantity
        return super()._compute_price(product, quantity, uom, date, currency=currency)
