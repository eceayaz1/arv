from odoo import _, models


class ProductProduct(models.Model):
    _inherit = "product.product"

    def _get_coflow_website_pricelist(self):
        website = self.env["website"].search([], limit=1)
        if not website:
            return self.env["product.pricelist"]
        public_user = self.env.ref("base.public_user")
        return website.with_user(public_user).pricelist_id

    def open_pricelist_rules(self):
        self.ensure_one()
        pricelist = self._get_coflow_website_pricelist()
        domain = [
            "|",
            "&", ("product_tmpl_id", "=", self.product_tmpl_id.id), ("applied_on", "=", "1_product"),
            "&", ("product_id", "=", self.id), ("applied_on", "=", "0_product_variant"),
            ("compute_price", "=", "fixed"),
            ("pricelist_id", "=", pricelist.id),
        ]
        context = {
            "default_product_id": self.id,
            "default_applied_on": "0_product_variant",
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
