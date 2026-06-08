# -*- coding: utf-8 -*-

import random

from odoo import api, fields, models


class ProductTemplate(models.Model):
    _inherit = "product.template"

    arv_shipping_description = fields.Html(
        string="Shipping Description",
        translate=True,
    )

    @staticmethod
    def _arv_to_date(value):
        if not value:
            return False
        if isinstance(value, str):
            value = fields.Datetime.to_datetime(value)
        return value.date() if hasattr(value, "date") else value

    def _get_arv_pricelist_quantities(self, product_or_template, website, date):
        return self._get_arv_pricelist_items(product_or_template, website, date).mapped("min_quantity")

    def _get_arv_pricelist_items(self, product_or_template, website, date):
        self.ensure_one()
        template = product_or_template.product_tmpl_id if product_or_template._name == "product.product" else product_or_template
        variant = product_or_template if product_or_template._name == "product.product" else self.env["product.product"]
        category_path = template.categ_id.parent_path or ""
        current_date = fields.Date.to_date(date)
        partner = self.env.user.partner_id.commercial_partner_id
        partner_account_type = partner._get_coflow_pricing_segment()
        account_type_candidates = self.env["product.pricelist.item"]._get_coflow_account_type_candidates(partner_account_type)
        return website.pricelist_id.item_ids.filtered(
            lambda item: item.min_quantity > 1
            and item.compute_price == "fixed"
            and (
                not item.coflow_account_type
                or item.coflow_account_type in account_type_candidates
            )
            and (not item.date_start or self._arv_to_date(item.date_start) <= current_date)
            and (not item.date_end or self._arv_to_date(item.date_end) >= current_date)
            and (
                item.applied_on == "3_global"
                or (item.applied_on == "2_product_category" and item.categ_id and f"{item.categ_id.id}/" in category_path)
                or (item.applied_on == "1_product" and item.product_tmpl_id == template)
                or (item.applied_on == "0_product_variant" and variant and item.product_id == variant)
            )
        ).sorted("min_quantity")

    def _get_arv_bulk_pricing(self, product_or_template, website, date, base_unit_price, currency):
        self.ensure_one()
        monetary = self.env["ir.qweb.field.monetary"]
        bulk_lines = []
        for item in self._get_arv_pricelist_items(product_or_template, website, date):
            qty = int(item.min_quantity) if float(item.min_quantity).is_integer() else item.min_quantity
            raw_bundle_price = item.fixed_price or 0.0
            bundle_price = item.currency_id._convert(
                raw_bundle_price,
                currency,
                self.env.company,
                fields.Date.to_date(date) if date else fields.Date.context_today(self),
            ) if item.currency_id and item.currency_id != currency else raw_bundle_price
            unit_price = bundle_price / item.min_quantity if item.min_quantity else bundle_price
            if unit_price >= base_unit_price:
                continue
            savings_per_unit = currency.round(base_unit_price - unit_price)
            discount = round(((base_unit_price - unit_price) / base_unit_price) * 100) if base_unit_price else 0
            bulk_lines.append({
                "qty": qty,
                "discount": int(discount),
                "unit_price": currency.round(unit_price),
                "unit_price_html": monetary.value_to_html(
                    round(currency.round(unit_price), 2),
                    {"display_currency": currency, "decimal_places": 2},
                ),
                "bundle_price_html": monetary.value_to_html(
                    round(currency.round(bundle_price), 2),
                    {"display_currency": currency, "decimal_places": 2},
                ),
                "savings_per_unit": savings_per_unit,
                "savings_per_unit_html": monetary.value_to_html(
                    round(savings_per_unit, 2),
                    {"display_currency": currency, "decimal_places": 2},
                ),
            })
        return bulk_lines

    @api.model
    def _get_arv_pricing_segment_label(self):
        partner = self.env.user.partner_id.commercial_partner_id
        segment = partner._get_coflow_pricing_segment()
        labels = dict(self.env["product.pricelist.item"]._fields["coflow_account_type"].selection)
        return labels.get(segment)

    def _get_arv_random_recommended_products(self, limit=8):
        self.ensure_one()
        alt_products = self.alternative_product_ids.filtered(
            lambda p: p.website_published and p.sale_ok and p.id != self.id
        )
        if alt_products:
            return alt_products[:limit]
        domain = [
            ("website_published", "=", True),
            ("sale_ok", "=", True),
            ("id", "!=", self.id),
        ]
        products = self.env["product.template"].search(domain)
        if not products:
            return products
        if len(products) <= limit:
            return products
        return self.browse(random.sample(products.ids, limit))

    def _get_arv_random_recommended_product_slides(self, limit=8, per_slide=4):
        self.ensure_one()
        website = self.env["website"].get_current_website()
        monetary = self.env["ir.qweb.field.monetary"]
        slides = []
        current_slide = []
        for product in self._get_arv_random_recommended_products(limit):
            combination_info = product._get_combination_info(only_template=True)
            stock_qty = int(product.product_variant_id.sudo().free_qty or 0)
            current_slide.append({
                "id": product.id,
                "name": product.name,
                "url": f"/shop/{self.env['ir.http']._slug(product)}",
                "image_url": f"/web/image/product.template/{product.id}/image_512",
                "default_code": product.product_variant_id.default_code or product.default_code or "",
                "stock_qty": stock_qty,
                "price_html": monetary.value_to_html(
                    round(combination_info["price"], 2),
                    {"display_currency": website.currency_id, "decimal_places": 2},
                ),
            })
            if len(current_slide) == per_slide:
                slides.append(current_slide)
                current_slide = []
        if current_slide:
            slides.append(current_slide)
        return slides

    @api.model
    def _get_arv_tagged_products(self, tag_name, limit=9):
        if not tag_name:
            return self.env["product.template"]
        tag = self.env["product.tag"].sudo().search([("name", "=", tag_name)], limit=1)
        if not tag:
            return self.env["product.template"]
        return self.env["product.template"].sudo().search([
            ("is_published", "=", True),
            ("sale_ok", "=", True),
            ("product_tag_ids", "in", tag.id),
        ], limit=limit)

    @api.model
    def _get_arv_tagged_product_slides(self, tag_name, limit=9, per_slide=3):
        website = self.env["website"].get_current_website()
        monetary = self.env["ir.qweb.field.monetary"]
        slides = []
        current_slide = []
        products = self._get_arv_tagged_products(tag_name, limit=limit)
        for product in products:
            combination_info = product._get_combination_info(only_template=True)
            stock_qty = int(product.product_variant_id.sudo().free_qty or 0)
            compare_price = combination_info.get("compare_list_price")
            current_slide.append({
                "id": product.id,
                "name": product.name,
                "url": product.website_url,
                "image_url": f"/web/image/product.template/{product.id}/image_512",
                "category_name": product.categ_id.name if product.categ_id else "Product",
                "default_code": product.product_variant_id.default_code or product.default_code or "",
                "stock_qty": stock_qty,
                "price_html": monetary.value_to_html(
                    round(combination_info["price"], 2),
                    {"display_currency": website.currency_id, "decimal_places": 2},
                ),
                "compare_price_html": monetary.value_to_html(
                    round(compare_price, 2),
                    {"display_currency": website.currency_id, "decimal_places": 2},
                ) if compare_price and compare_price > combination_info["price"] else False,
                "uom_name": product.uom_name or "Bekijk product",
            })
            if len(current_slide) == per_slide:
                slides.append(current_slide)
                current_slide = []
        if current_slide:
            slides.append(current_slide)
        return slides

    def _get_additionnal_combination_info(self, product_or_template, quantity, date, website):
        combination_info = super()._get_additionnal_combination_info(
            product_or_template, quantity, date, website
        )
        monetary = self.env["ir.qweb.field.monetary"]
        total_qty = quantity or 1.0
        total_list_price = combination_info["currency"].round(combination_info["list_price"] * total_qty)
        combination_info["arv_bulk_pricing"] = self._get_arv_bulk_pricing(
            product_or_template,
            website,
            date,
            combination_info["price"],
            combination_info["currency"],
        )
        opts_2dp = {"display_currency": combination_info["currency"], "decimal_places": 2}
        combination_info["arv_base_unit_price_html"] = monetary.value_to_html(
            round(combination_info["price"], 2),
            opts_2dp,
        )
        tax_pct = sum(
            product_or_template.taxes_id
            .filtered(lambda t: t.amount_type == 'percent' and not t.price_include)
            .mapped('amount')
        )
        incl_unit_price = round(
            combination_info["price"] * (1 + tax_pct / 100.0), 2
        ) if tax_pct else round(combination_info["price"], 2)
        combination_info["arv_tax_pct"] = tax_pct
        combination_info["arv_incl_unit_price_html"] = monetary.value_to_html(
            incl_unit_price,
            opts_2dp,
        )
        total_incl_price = combination_info["currency"].round(incl_unit_price * total_qty)
        total_list_incl_price = combination_info["currency"].round(
            combination_info["list_price"] * (1 + tax_pct / 100.0) * total_qty
        ) if tax_pct else total_list_price
        combination_info["arv_pricing_segment_label"] = self._get_arv_pricing_segment_label()
        combination_info["arv_total_price"] = total_incl_price
        combination_info["arv_total_list_price"] = total_list_incl_price
        if combination_info.get("compare_list_price"):
            combination_info["arv_total_compare_list_price"] = combination_info["currency"].round(
                combination_info["compare_list_price"] * (1 + tax_pct / 100.0) * total_qty
            )
        return combination_info
