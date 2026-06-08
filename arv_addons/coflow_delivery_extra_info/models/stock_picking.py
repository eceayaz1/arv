# -*- coding: utf-8 -*-

from odoo import api, fields, models


class StockPicking(models.Model):
    _inherit = "stock.picking"

    _delivery_info_fields = (
        "delivery_time_window",
        "delivery_has_forklift",
        "delivery_contact_phone",
        "delivery_note",
    )

    delivery_time_window = fields.Char(
        string="Delivery Time Window",
        help="Preferred delivery time range at the destination, for example 09:00 - 12:00.",
    )
    delivery_has_forklift = fields.Boolean(
        string="Forklift Available",
        help="Indicates whether there is a forklift/unloading vehicle at the delivery location.",
    )
    delivery_contact_phone = fields.Char(
        string="Delivery Contact Phone",
        help="Phone number for the contact person at the delivery location.",
    )
    delivery_note = fields.Text(
        string="Delivery Note",
        help="Delivery-specific note printed on the delivery slip.",
    )

    def _get_partner_delivery_info_vals(self, partner=None):
        partner = partner or self.partner_id
        if not partner:
            return {}
        source_partner = partner
        if not (
            partner.delivery_time_window
            or partner.delivery_has_forklift
            or partner.delivery_contact_phone
            or partner.delivery_note
        ):
            source_partner = partner.parent_id or partner.commercial_partner_id or partner
        return {
            "delivery_time_window": source_partner.delivery_time_window or False,
            "delivery_has_forklift": source_partner.delivery_has_forklift,
            "delivery_contact_phone": source_partner.delivery_contact_phone or False,
            "delivery_note": source_partner.delivery_note or False,
        }

    @api.onchange("partner_id")
    def _onchange_partner_id_delivery_info(self):
        for picking in self:
            if picking.partner_id:
                picking.update(picking._get_partner_delivery_info_vals())

    def _apply_missing_partner_delivery_defaults(self):
        for picking in self.filtered("partner_id"):
            partner_vals = picking._get_partner_delivery_info_vals()
            update_vals = {}
            for field_name in self._delivery_info_fields:
                if not picking[field_name] and partner_vals.get(field_name):
                    update_vals[field_name] = partner_vals[field_name]
            if update_vals:
                super(StockPicking, picking).write(update_vals)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            partner_id = vals.get("partner_id")
            if not partner_id:
                continue
            partner = self.env["res.partner"].browse(partner_id)
            partner_vals = self._get_partner_delivery_info_vals(partner)
            for field_name, value in partner_vals.items():
                vals.setdefault(field_name, value)
        pickings = super().create(vals_list)
        pickings._apply_missing_partner_delivery_defaults()
        return pickings

    def write(self, vals):
        if vals.get("partner_id"):
            partner = self.env["res.partner"].browse(vals["partner_id"])
            partner_vals = self._get_partner_delivery_info_vals(partner)
            for field_name, value in partner_vals.items():
                vals.setdefault(field_name, value)
        res = super().write(vals)
        if vals.get("partner_id"):
            self._apply_missing_partner_delivery_defaults()
        return res
