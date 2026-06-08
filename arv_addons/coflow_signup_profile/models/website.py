from odoo.http import request

from odoo import fields, models


class Website(models.Model):
    _inherit = "website"

    coflow_particulier_pricelist_id = fields.Many2one(
        comodel_name="product.pricelist",
        string="Particulier Pricelist",
        domain="[('company_id', 'in', [False, company_id])]",
        help="Pricelist applied to users registered as particulier.",
    )
    coflow_zakelijk_pricelist_id = fields.Many2one(
        comodel_name="product.pricelist",
        string="Zakelijk Pricelist",
        domain="[('company_id', 'in', [False, company_id])]",
        help="Pricelist applied to users registered as zakelijk.",
    )

    def _get_coflow_default_account_type(self, partner=None):
        partner = (partner or self.env.user.partner_id).commercial_partner_id
        return partner.coflow_account_type or "particulier"

    def _get_coflow_preferred_pricelist(self, partner=None):
        self.ensure_one()
        partner = (partner or self.env.user.partner_id).commercial_partner_id
        country_code = request and request.geoip.country_code or False

        pricelists = [
            partner.specific_property_product_pricelist,
            partner._get_coflow_pricelist_from_website(
                website=self,
                account_type=self._get_coflow_default_account_type(partner=partner),
            ),
        ]
        for pricelist in pricelists:
            if not pricelist:
                continue
            if not pricelist._is_available_on_website(self):
                continue
            if country_code and not pricelist._is_available_in_country(country_code):
                continue
            return pricelist
        return self.env["product.pricelist"]

    def _get_current_pricelist(self):
        self.ensure_one()
        self = self.with_company(self.company_id)
        if not (request and request.session.get("website_sale_current_pl")):
            pricelist = self._get_coflow_preferred_pricelist()
            if pricelist:
                return pricelist
        return super()._get_current_pricelist()

    def sale_get_order(self, force_create=False):
        order = super().sale_get_order(force_create=force_create)
        if not order:
            return order

        preferred_pricelist = self._get_coflow_preferred_pricelist(order.partner_id)
        if preferred_pricelist and order.pricelist_id != preferred_pricelist:
            order._cart_update_pricelist(pricelist_id=preferred_pricelist.id)
            if request:
                request.session["website_sale_current_pl"] = preferred_pricelist.id
            self.invalidate_recordset(["pricelist_id"])
        return order
