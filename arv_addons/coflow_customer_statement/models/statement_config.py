# -*- coding: utf-8 -*-
from odoo import api, fields, models


class StatementConfig(models.Model):
    _name = 'coflow.statement.config'
    _description = 'Customer Statement Configuration'
    _inherit = ['coflow.statement.scheduler.mixin']
    _rec_name = 'company_id'

    company_id = fields.Many2one(
        'res.company',
        string='Şirket',
        required=True,
        default=lambda self: self.env.company,
        ondelete='cascade',
    )

    # === Haftalık Ekstre Ayarları ===
    weekly_statement_active = fields.Boolean(
        string='Haftalık Ekstre Gönderimini Etkinleştir',
        default=False,
    )
    weekly_day = fields.Selection([
        ('0', 'Pazartesi'),
        ('1', 'Salı'),
        ('2', 'Çarşamba'),
        ('3', 'Perşembe'),
        ('4', 'Cuma'),
        ('5', 'Cumartesi'),
        ('6', 'Pazar'),
    ], string='Gönderim Günü', default='4',
        help='Haftalık ekstrenin gönderileceği gün')
    min_balance = fields.Float(
        string='Minimum Bakiye (₺)',
        default=0.0,
        help='Yalnızca bu tutarın üzerinde bakiyesi olan müşterilere gönderilir',
    )
    only_debtors = fields.Boolean(
        string='Yalnızca Borçlu Müşteriler',
        default=True,
        help='İşaretlenirse sadece alacak bakiyesi pozitif olan müşterilere gönderilir',
    )
    statement_months = fields.Integer(
        string='Ekstre Dönemi (Ay)',
        default=1,
        help='Ekstreye kaç aylık hareket dahil edilecek',
    )
    statement_email_template_id = fields.Many2one(
        'mail.template',
        string='Ekstre E-posta Şablonu',
        domain=[('model', '=', 'coflow.customer.statement.wizard')],
        help='Boş bırakılırsa varsayılan şablon kullanılır',
    )

    # === Follow-up Ayarları ===
    followup_active = fields.Boolean(
        string='Otomatik Follow-up Gönderimini Etkinleştir',
        default=False,
    )

    @api.model
    def _get_or_create_config(self, company=None):
        """Şirket için ayar kaydını getir veya oluştur."""
        company = company or self.env.company
        config = self.search([('company_id', '=', company.id)], limit=1)
        if not config:
            config = self.create({'company_id': company.id})
        return config
