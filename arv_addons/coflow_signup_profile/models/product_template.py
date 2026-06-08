from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class ProductTemplate(models.Model):
    _inherit = "product.template"

    coflow_product_file = fields.Binary(
        string="Product File",
        attachment=True,
    )
    coflow_product_file_name = fields.Char(string="Product File Name")

    def _get_coflow_website_pricelist(self):
        website = self.env["website"].search([], limit=1)
        if not website:
            return self.env["product.pricelist"]
        public_user = self.env.ref("base.public_user")
        return website.with_user(public_user).pricelist_id

    def _get_coflow_pricelist_rule_context(self):
        pricelist = self._get_coflow_website_pricelist()
        return {
            "default_pricelist_id": pricelist.id,
            "search_default_coflow_website_pricelist": 1,
            "coflow_website_pricelist_id": pricelist.id,
        }

    def _get_coflow_pricelist_display_rule(self, pricelist, partner=None, date=False):
        self.ensure_one()
        partner = (partner or self.env.user.partner_id).commercial_partner_id
        partner_account_type = partner._get_coflow_pricing_segment()
        account_type_candidates = self.env["product.pricelist.item"]._get_coflow_account_type_candidates(partner_account_type)
        price_date = fields.Date.to_date(date) if date else fields.Date.context_today(self)
        category_path = self.categ_id.parent_path or ""
        return pricelist.item_ids.filtered(
            lambda item:
                item.compute_price == "fixed"
                and item.min_quantity > 1
                and (
                    not item.coflow_account_type
                    or item.coflow_account_type in account_type_candidates
                )
                and (not item.date_start or fields.Date.to_date(item.date_start) <= price_date)
                and (not item.date_end or fields.Date.to_date(item.date_end) >= price_date)
                and (
                    item.applied_on == "3_global"
                    or (item.applied_on == "2_product_category" and item.categ_id and f"{item.categ_id.id}/" in category_path)
                    or (item.applied_on == "1_product" and item.product_tmpl_id == self)
                    or (item.applied_on == "0_product_variant" and self.product_variant_count == 1 and item.product_id == self.product_variant_id)
                )
        ).sorted("min_quantity")[:1]

    def _get_sales_prices(self, website):
        res = super()._get_sales_prices(website)
        if not self:
            return res

        currency = website.currency_id
        fiscal_position = website.fiscal_position_id.sudo()
        date = fields.Date.context_today(self)
        partner = self.env.user.partner_id.commercial_partner_id
        for template in self:
            rule = template._get_coflow_pricelist_display_rule(website.pricelist_id, partner=partner, date=date)
            if not rule:
                continue
            price_data = rule._get_display_price_data(currency=currency, date=date)
            if not price_data:
                continue

            unit_price = price_data["unit_price"]
            product_taxes = template.sudo().taxes_id._filter_taxes_by_company(self.env.company)
            taxes = fiscal_position.map_tax(product_taxes)
            if product_taxes:
                unit_price = self._apply_taxes_to_price(
                    unit_price,
                    currency,
                    product_taxes,
                    taxes,
                    template,
                    website=website,
                )

            res[template.id] = {
                "price_reduce": unit_price,
            }

        # Round all website prices to 2 decimal places for display
        for price_vals in res.values():
            for key in ('price_reduce', 'base_price'):
                if key in price_vals and price_vals[key]:
                    price_vals[key] = round(price_vals[key], 2)
        return res

    def _get_combination_info(self, combination=False, product_id=False, add_qty=1.0,
                              parent_combination=False, only_template=False):
        res = super()._get_combination_info(
            combination=combination,
            product_id=product_id,
            add_qty=add_qty,
            parent_combination=parent_combination,
            only_template=only_template,
        )
        if self.env.context.get('website_id'):
            for key in ('price', 'list_price', 'compare_list_price'):
                if res.get(key):
                    res[key] = round(res[key], 2)
        return res

    @api.constrains('is_published', 'type')
    def _check_service_not_published(self):
        for product in self:
            if product.type == 'service' and product.is_published:
                raise ValidationError(
                    _("Hizmet türündeki ürünler web sitesinde yayınlanamaz: %s") % product.name
                )

    def write(self, vals):
        res = super().write(vals)
        if 'active' in vals and not vals['active']:
            self.filtered('is_published').write({'is_published': False})
        return res

    def open_pricelist_rules(self):
        self.ensure_one()
        pricelist = self._get_coflow_website_pricelist()
        domain = [
            "|",
            ("product_tmpl_id", "=", self.id),
            ("product_id", "in", self.product_variant_ids.ids),
            ("compute_price", "=", "fixed"),
            ("pricelist_id", "=", pricelist.id),
        ]
        context = {
            "default_product_tmpl_id": self.id,
            "default_applied_on": "1_product",
            "product_without_variants": self.product_variant_count == 1,
            "search_default_visible": True,
            **self._get_coflow_pricelist_rule_context(),
        }
        return {
            "name": _("Price Rules"),
            "view_mode": "list,form",
            "views": [(self.env.ref("product.product_pricelist_item_tree_view_from_product").id, "list")],
            "res_model": "product.pricelist.item",
            "type": "ir.actions.act_window",
            "target": "current",
            "domain": domain,
            "context": context,
        }
