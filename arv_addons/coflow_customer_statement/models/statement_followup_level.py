# -*- coding: utf-8 -*-
from odoo import fields, models


class StatementFollowupLevel(models.Model):
    _name = 'coflow.statement.followup.level'
    _description = 'Müşteri Ekstre Follow-up Seviyesi'
    _order = 'delay_days asc'

    name = fields.Char(
        string='Seviye Adı',
        required=True,
        translate=True,
        help='Örn: 1. Uyarı, 2. Uyarı, Kritik Uyarı',
    )
    delay_days = fields.Integer(
        string='Gecikme Günü',
        required=True,
        default=7,
        help='Bu seviye kaç gün gecikme sonrasında tetiklenir',
    )
    email_subject = fields.Char(
        string='E-posta Konusu',
        help='Konu satırı. Yer tutucular: [[partner_name]], [[company_name]], [[overdue_days]], [[overdue_amount]], [[currency]]',
        default='Vadesi Geçmiş Bakiye Hatırlatması - [[company_name]]',
    )
    body_html = fields.Html(
        string='E-posta İçeriği',
        translate=True,
        help=(
            'HTML e-posta içeriği. Yer tutucular:\n'
            '[[partner_name]] - Müşteri adı\n'
            '[[company_name]] - Şirket adı\n'
            '[[overdue_days]] - Maksimum gecikme günü\n'
            '[[overdue_amount]] - Toplam vadesi geçmiş tutar\n'
            '[[currency]] - Para birimi sembolü\n'
            '[[overdue_table]] - Vadesi geçmiş faturalar tablosu'
        ),
    )
    template_id = fields.Many2one(
        'mail.template',
        string='Odoo E-posta Şablonu',
        domain=[('model', '=', 'res.partner')],
        help='İsteğe bağlı: Odoo mail template. Seçilirse E-posta İçeriği alanı yoksayılır.',
    )
    sequence = fields.Integer(
        string='Sıra',
        default=10,
    )
    active = fields.Boolean(
        string='Aktif',
        default=True,
    )
    auto_send = fields.Boolean(
        string='Otomatik Gönderim',
        default=True,
        help='Pasif yapılırsa bu seviye otomatik gönderimde atlanır',
    )
    company_id = fields.Many2one(
        'res.company',
        string='Şirket',
        help='Boş bırakılırsa tüm şirketler için geçerlidir',
    )
    description = fields.Text(
        string='Dahili Notlar',
    )
    color = fields.Integer(
        string='Renk',
        default=0,
    )
