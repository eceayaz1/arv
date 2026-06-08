# -*- coding: utf-8 -*-
from odoo import fields, models, _


class ResPartner(models.Model):
    _inherit = 'res.partner'

    # ─── Otomatik gönderim opt-out ───────────────────────────────
    statement_opt_out = fields.Boolean(
        string='Otomatik Ekstre Gönderimi Durdur',
        default=False,
        help='İşaretlenirse bu müşteriye haftalık ekstre ve follow-up maili gönderilmez.',
    )

    # ─── Follow-up takip alanları ─────────────────────────────────
    last_followup_date = fields.Date(
        string='Son Follow-up Tarihi',
        readonly=True,
        help='Bu müşteriye en son follow-up mailin gönderildiği tarih',
    )
    last_followup_level_id = fields.Many2one(
        'coflow.statement.followup.level',
        string='Son Follow-up Seviyesi',
        readonly=True,
        ondelete='set null',
        help='En son gönderilen follow-up seviyesi',
    )

    # ─── Dummy field (backward compat) ────────────────────────────
    customer_report_ids = fields.One2many(
        'coflow.customer.statement.wizard',
        'id',
        string='Customer Reports',
        compute='_compute_customer_report_ids',
        store=False,
    )

    def _compute_customer_report_ids(self):
        """Dummy compute method - always returns empty recordset"""
        for partner in self:
            partner.customer_report_ids = False

    def action_open_customer_statement(self):
        """Partner formundan müşteri ekstresi wizard'ını aç."""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Müşteri Ekstresi'),
            'res_model': 'coflow.customer.statement.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_partner_ids': [(6, 0, [self.id])],
                'default_company_id': self.env.company.id,
            },
        }

    def action_open_statement_logs(self):
        """Partner formundan ekstre gönderim loglarını aç."""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Ekstre Gönderim Geçmişi'),
            'res_model': 'coflow.statement.log',
            'view_mode': 'list,form',
            'domain': [('partner_id', '=', self.id)],
            'context': {'default_partner_id': self.id},
        }
