# -*- coding: utf-8 -*-

from odoo import fields, models


class ResPartner(models.Model):
    _inherit = "res.partner"

    delivery_time_window = fields.Char(
        string="Delivery Time Window",
        help="Default delivery time range for this contact, for example 09:00 - 12:00.",
    )
    delivery_has_forklift = fields.Boolean(
        string="Forklift Available",
        help="Default forklift/unloading availability for this contact.",
    )
    delivery_contact_phone = fields.Char(
        string="Delivery Contact Phone",
        help="Default delivery contact phone for this contact.",
    )
    delivery_note = fields.Text(
        string="Delivery Note",
        help="Default delivery note for this contact.",
    )

    def _get_related_pickings(self):
        self.ensure_one()
        return self.env["stock.picking"].search([
            ("partner_id", "child_of", self.id),
        ])

    def _sync_delivery_defaults_to_pickings(self, vals):
        sync_fields = {
            "delivery_time_window",
            "delivery_has_forklift",
            "delivery_contact_phone",
            "delivery_note",
        }
        changed_fields = sync_fields & set(vals)
        if not changed_fields:
            return
        for partner in self:
            pickings = partner._get_related_pickings()
            partner_vals = {}
            for field_name in changed_fields:
                partner_vals[field_name] = partner[field_name] or False
            for picking in pickings:
                update_vals = {}
                for field_name in changed_fields:
                    old_value = vals.get(field_name, False) or False
                    current_value = picking[field_name] or False
                    if current_value in (False, old_value):
                        update_vals[field_name] = partner_vals[field_name]
                if update_vals:
                    picking.write(update_vals)

    def write(self, vals):
        sync_fields = {
            "delivery_time_window",
            "delivery_has_forklift",
            "delivery_contact_phone",
            "delivery_note",
        }
        changed_fields = sync_fields & set(vals)
        previous_vals_by_partner = {}
        if changed_fields:
            for partner in self:
                previous_vals_by_partner[partner.id] = {
                    field_name: partner[field_name] or False for field_name in changed_fields
                }

        res = super().write(vals)
        if changed_fields:
            for partner in self:
                partner._sync_delivery_defaults_to_pickings(previous_vals_by_partner[partner.id])
        return res
