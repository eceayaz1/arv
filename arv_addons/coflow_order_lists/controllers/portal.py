# -*- coding: utf-8 -*-

from odoo import _, http
from odoo.addons.portal.controllers.portal import CustomerPortal, pager as portal_pager
from odoo.http import request


class CoflowOrderListPortal(CustomerPortal):

    def _get_portal_partner(self):
        return request.env.user.partner_id.commercial_partner_id

    def _get_order_lists_domain(self):
        website = request.env["website"].get_current_website()
        return [
            ("partner_id", "=", self._get_portal_partner().id),
            ("website_id", "=", website.id),
            ("active", "=", True),
        ]

    def _prepare_home_portal_values(self, counters):
        values = super()._prepare_home_portal_values(counters)
        if "order_list_count" in counters:
            values["order_list_count"] = request.env["coflow.order.list"].sudo().search_count(self._get_order_lists_domain())
        return values

    def _check_access_list(self, list_id):
        order_list = request.env["coflow.order.list"].sudo().browse(list_id).exists()
        if not order_list or order_list.partner_id != self._get_portal_partner():
            return request.not_found()
        return order_list

    def _get_recently_ordered_products(self, website, limit=12):
        SaleOrderLine = request.env["sale.order.line"].sudo()
        lines = SaleOrderLine.search([
            ("order_partner_id", "child_of", self._get_portal_partner().id),
            ("order_id.state", "in", ["sale", "done"]),
            ("product_template_id.website_published", "=", True),
        ], order="create_date desc")
        seen = set()
        products = []
        monetary = request.env["ir.qweb.field.monetary"]
        for line in lines:
            product = line.product_template_id
            if not product or product.id in seen:
                continue
            seen.add(product.id)
            combination_info = product._get_combination_info(only_template=True)
            products.append({
                "id": product.id,
                "name": product.name,
                "url": product.website_url,
                "image_url": f"/web/image/product.template/{product.id}/image_512",
                "default_code": product.product_variant_id.default_code or product.default_code or "",
                "price_html": monetary.value_to_html(
                    combination_info["price"],
                    {"display_currency": website.currency_id},
                ),
            })
            if len(products) >= limit:
                break
        return [products[index:index + 4] for index in range(0, len(products), 4)]

    def _get_product_search_domain(self, website, search=""):
        domain = [
            ("sale_ok", "=", True),
            ("website_published", "=", True),
            "|",
            ("website_id", "=", False),
            ("website_id", "=", website.id),
        ]
        if search:
            domain = ["|", "|", ("name", "ilike", search), ("default_code", "ilike", search), ("barcode", "ilike", search)] + domain
        return domain

    @http.route(["/my/order-lists"], type="http", auth="user", website=True)
    def portal_order_lists(self, **kw):
        values = self._prepare_portal_layout_values()
        website = request.env["website"].get_current_website()
        order_lists = request.env["coflow.order.list"].sudo().search(self._get_order_lists_domain())
        values.update({
            "page_name": "order_lists",
            "order_lists": order_lists,
            "recent_product_slides": self._get_recently_ordered_products(website),
        })
        return request.render("coflow_order_lists.portal_my_order_lists", values)

    @http.route(["/my/order-lists/create"], type="http", auth="user", website=True, methods=["POST"])
    def portal_order_lists_create(self, **post):
        name = (post.get("name") or "").strip()
        if name:
            request.env["coflow.order.list"].sudo().create({
                "name": name,
                "partner_id": self._get_portal_partner().id,
                "website_id": request.env["website"].get_current_website().id,
            })
        return request.redirect("/my/order-lists")

    @http.route(["/my/order-lists/<int:list_id>", "/my/order-lists/<int:list_id>/page/<int:page>"], type="http", auth="user", website=True)
    def portal_order_list_detail(self, list_id, page=1, search="", **kw):
        order_list = self._check_access_list(list_id)
        if not order_list:
            return order_list
        website = request.env["website"].get_current_website()
        Product = request.env["product.template"].sudo()
        domain = self._get_product_search_domain(website, search=search)
        product_count = Product.search_count(domain)
        pager = portal_pager(
            url=f"/my/order-lists/{order_list.id}",
            total=product_count,
            page=page,
            step=12,
            url_args={"search": search},
        )
        products = Product.search(domain, offset=pager["offset"], limit=12, order="name asc")
        values = self._prepare_portal_layout_values()
        values.update({
            "page_name": "order_list",
            "order_list": order_list,
            "products": products,
            "search": search,
            "pager": pager,
            "recent_product_slides": self._get_recently_ordered_products(website),
        })
        return request.render("coflow_order_lists.portal_order_list_detail", values)

    @http.route(["/my/order-lists/<int:list_id>/add"], type="http", auth="user", website=True, methods=["POST"])
    def portal_order_list_add(self, list_id, product_id=None, quantity=1, **post):
        order_list = self._check_access_list(list_id)
        if not order_list:
            return order_list
        product = request.env["product.template"].sudo().browse(int(product_id)).exists()
        if product:
            order_list.add_product(product, quantity=quantity)
        return request.redirect(f"/my/order-lists/{list_id}")

    @http.route(["/my/order-lists/<int:list_id>/line/<int:line_id>/update"], type="http", auth="user", website=True, methods=["POST"])
    def portal_order_list_line_update(self, list_id, line_id, quantity=1, **post):
        order_list = self._check_access_list(list_id)
        if not order_list:
            return order_list
        line = order_list.line_ids.filtered(lambda rec: rec.id == line_id)[:1]
        if line:
            qty = max(float(quantity or 1), 1.0)
            line.sudo().write({"quantity": qty})
        return request.redirect(f"/my/order-lists/{list_id}")

    @http.route(["/my/order-lists/<int:list_id>/line/<int:line_id>/remove"], type="http", auth="user", website=True, methods=["POST"])
    def portal_order_list_line_remove(self, list_id, line_id, **post):
        order_list = self._check_access_list(list_id)
        if not order_list:
            return order_list
        line = order_list.line_ids.filtered(lambda rec: rec.id == line_id)[:1]
        if line:
            line.sudo().unlink()
        return request.redirect(f"/my/order-lists/{list_id}")

    @http.route(["/my/order-lists/<int:list_id>/cart"], type="http", auth="user", website=True, methods=["POST"])
    def portal_order_list_add_to_cart(self, list_id, **post):
        order_list = self._check_access_list(list_id)
        if not order_list:
            return order_list
        sale_order = request.website.sale_get_order(force_create=True)
        for line in order_list.line_ids:
            variant = line.product_tmpl_id.product_variant_id
            if variant:
                sale_order._cart_update(product_id=variant.id, add_qty=line.quantity)
        return request.redirect("/shop/cart")
