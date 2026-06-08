# -*- coding: utf-8 -*-
from odoo import fields, models


class StatementLog(models.Model):
    _name = 'coflow.statement.log'
    _description = 'Ekstre E-posta Gönderim Logu'
    _order = 'send_date desc'
    _rec_name = 'partner_id'

    partner_id = fields.Many2one(
        'res.partner',
        string='Müşteri',
        required=True,
        ondelete='cascade',
        index=True,
    )
    company_id = fields.Many2one(
        'res.company',
        string='Şirket',
        required=True,
        default=lambda self: self.env.company,
        index=True,
    )
    send_date = fields.Datetime(
        string='Gönderim Tarihi',
        required=True,
        default=fields.Datetime.now,
        index=True,
    )
    log_type = fields.Selection([
        ('weekly_statement', 'Haftalık Ekstre'),
        ('followup', 'Follow-up Hatırlatması'),
    ], string='Tür', required=True, index=True)
    followup_level_id = fields.Many2one(
        'coflow.statement.followup.level',
        string='Follow-up Seviyesi',
        ondelete='set null',
    )
    followup_days = fields.Integer(
        string='Gecikme Günü',
        help='Mail gönderildiğinde müşterinin maksimum gecikme gün sayısı',
    )
    state = fields.Selection([
        ('sent', 'Gönderildi'),
        ('error', 'Hata'),
    ], string='Durum', required=True, default='sent', index=True)
    error_message = fields.Text(
        string='Hata Detayı',
    )
    email_to = fields.Char(
        string='Gönderilen Adres',
    )
    overdue_amount = fields.Float(
        string='Vadesi Geçmiş Tutar',
        digits='Account',
    )
    net_balance = fields.Float(
        string='Net Bakiye',
        digits='Account',
    )
    log_type_label = fields.Char(
        string='Tür Etiketi',
        compute='_compute_log_type_label',
        store=False,
    )

    def _compute_log_type_label(self):
        labels = {
            'weekly_statement': 'Haftalık Ekstre',
            'followup': 'Follow-up',
        }
        for rec in self:
            rec.log_type_label = labels.get(rec.log_type, rec.log_type)
