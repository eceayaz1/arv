# -*- coding: utf-8 -*-
from odoo import api, fields, models


class AccountMove(models.Model):
    _inherit = 'account.move'

    customer_balance = fields.Monetary(
        string='Customer Balance',
        currency_field='currency_id',
        compute='_compute_customer_balance',
        store=True,
        help='Total balance of the customer after this invoice'
    )

    @api.depends('state', 'partner_id', 'amount_total_signed', 'payment_state')
    def _compute_customer_balance(self):
        for move in self:
            if move.partner_id and move.move_type in ('out_invoice', 'out_refund', 'in_invoice', 'in_refund'):
                # Get the commercial partner (parent company)
                partner = move.partner_id.commercial_partner_id

                # Calculate total receivable/payable balance
                if move.move_type in ('out_invoice', 'out_refund'):
                    # Customer invoices - receivable
                    move.customer_balance = partner.credit - partner.debit
                else:
                    # Vendor bills - payable
                    move.customer_balance = partner.debit - partner.credit
            else:
                move.customer_balance = 0.0

    def action_post(self):
        """Override to recompute customer balance after posting"""
        res = super().action_post()
        # Recompute balance for all invoices of the same partner
        for move in self:
            if move.partner_id and move.move_type in ('out_invoice', 'out_refund', 'in_invoice', 'in_refund'):
                partner = move.partner_id.commercial_partner_id
                # Recompute balance for all posted invoices of this partner
                related_moves = self.search([
                    ('partner_id.commercial_partner_id', '=', partner.id),
                    ('move_type', 'in', ('out_invoice', 'out_refund', 'in_invoice', 'in_refund')),
                    ('state', '=', 'posted')
                ])
                related_moves._compute_customer_balance()
        return res
