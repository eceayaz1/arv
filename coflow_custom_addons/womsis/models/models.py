# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
import requests
from datetime import datetime
from datetime import timedelta
from odoo.exceptions import UserError, ValidationError
import logging

_logger = logging.getLogger(__name__)


class VomsisResCompany(models.Model):
    _inherit = 'res.company'

    vomsis_api_base = fields.Char(string="Vomsis API Base URL", default='https://developers.vomsis.com/api/v2')
    vomsis_app_key = fields.Char(string="Vomsis App Key")
    vomsis_app_secret = fields.Char(string="Vomsis App Secret")
    vomsis_interval_days = fields.Integer(string="Days", default=5)
    vomsis_start_date = fields.Date()
    vomsis_end_date = fields.Date()

    @api.onchange('vomsis_end_date')
    def _onchange_end_date(self):
        if self.vomsis_start_date and self.vomsis_end_date:
            delta = (self.vomsis_end_date-self.vomsis_start_date).days
            if delta > self.vomsis_interval_days:
                raise ValidationError (_("The differences can't be bigger than %s.", self.vomsis_interval_days))


class VomsisBank(models.Model):
    _name = 'vomsis.bank'
    _description = 'Vomsis Bank'

    name = fields.Char(string='Banka Adı', required=True)
    title = fields.Char(string='Banka Ünvanı')
    order = fields.Integer(string='Sıra')
    accounts = fields.One2many('vomsis.bank.account', 'bank_id', string='Hesaplar')


class VomsisBankAccount(models.Model):
    _name = 'vomsis.bank.account'
    _description = 'Vomsis Bank Account'

    name = fields.Char(string='Şube Adı', required=True)
    iban = fields.Char(string='IBAN')
    account_number = fields.Char(string='Hesap Numarası')
    currency = fields.Char(string='Para Birimi')
    balance = fields.Float(string='Bakiye')
    branch_id = fields.Char(string='Şube Kodu')
    custom_iban = fields.Char(string='Özel IBAN')
    status = fields.Integer(string='Durum')
    b_order = fields.Integer(string='Sıra')
    product_code = fields.Char(string='Ürün Kodu')
    bank_id = fields.Many2one('vomsis.bank', string='Banka')
    transactions = fields.One2many('vomsis.bank.transaction', 'bank_account_id', string='Hareketler')


class VomsisBankTransaction(models.Model):
    _name = 'vomsis.bank.transaction'
    _description = 'Vomsis Bank Transaction'

    hareket_id = fields.Integer(string='Hareket ID', required=True)
    vms_transaction_type = fields.Char(string='VMS Transaction Type')
    bank_account_id = fields.Many2one('vomsis.bank.account', string='Bank Account')
    transaction_type = fields.Char(string='Transaction Type')
    mt940transaction_type = fields.Char(string='MT940 Transaction Type')
    system_date = fields.Datetime(string='System Date')
    accounting_date = fields.Datetime(string='Accounting Date')
    sender_identity_number = fields.Char(string='Sender Identity Number')
    sender_name = fields.Char(string='Sender Name')
    sender_branch = fields.Char(string='Sender Branch')
    sender_title = fields.Char(string='Sender Title')
    sender_iban = fields.Char(string='Sender IBAN')
    sender_taxno = fields.Char(string='Sender Tax Number')
    reciever_iban = fields.Char(string='Receiver IBAN')
    opponent_title = fields.Char(string='Opponent Title')
    opponent_iban = fields.Char(string='Opponent IBAN')
    opponent_taxno = fields.Char(string='Opponent Tax Number')
    fis_no = fields.Char(string='Fis No')
    payer_tax_no = fields.Char(string='Payer Tax Number')
    description = fields.Text(string='Description')
    fec_name = fields.Char(string='Currency')
    amount = fields.Float(string='Amount')
    current_balance = fields.Float(string='Current Balance')
    resource_code = fields.Char(string='Resource Code')
    type = fields.Selection([
        ('borclu', 'Borçlu'),
        ('alacakli', 'Alacaklı')
    ], string='Type')
    note = fields.Text(string='Note')
    order = fields.Char(string='Order')
    created_at = fields.Datetime(string='Created At', default=lambda self: fields.Datetime.now())

    _sql_constraints = [
        ('unique_hareket_id', 'unique(hareket_id)', 'Hareket ID değeri benzersiz olmalıdır.')
    ]

    @api.model
    def _vomsis_get_token(self):
        company = self.env.company
        url = f"{company.vomsis_api_base}/authenticate"
        payload = {
            "app_key": company.vomsis_app_key,
            "app_secret": company.vomsis_app_secret,
        }
        try:
            response = requests.post(url, json=payload, timeout=10)
            response.raise_for_status()
            data = response.json()
            if data.get('status') != 'success':
                raise UserError(_("Token alınamadı: %s") % data.get('message'))
            return f"Bearer {data.get('token')}"
        except requests.exceptions.RequestException as e:
            raise UserError(_("API bağlantı hatası: %s") % str(e))

    @api.model
    def _vomsis_fetch_transactions(self, start_date, end_date):
        token = self._vomsis_get_token()
        company = self.env.company
        url = f"{company.vomsis_api_base}/transactions"
        headers = {
            'Authorization': token,
            'Content-Type': 'application/json'
        }
        params = {
            'beginDate': start_date.strftime("%d-%m-%Y"),
            'endDate': end_date.strftime("%d-%m-%Y"),
        }
        response = requests.get(url, headers=headers, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()

        _logger.error("@@@@@ json: %s", data)
        
        if data.get('status') != 'success':
            raise UserError(_("Vomsis'ten veri alınamadı: %s") % data.get('message'))

        for trx in data.get('transactions', []):
            if not self.search([('hareket_id', '=', trx.get('id'))]):
                account = self.env['vomsis.bank.account'].search([('iban', '=', trx.get('bank_account_id'))], limit=1)
                self.create({
                    'hareket_id': trx.get('id'),
                    'vms_transaction_type': trx.get('vms_transaction_type'),
                    'bank_account_id': account.id if account else False,
                    'transaction_type': trx.get('transaction_type'),
                    'mt940transaction_type': trx.get('mt940transaction_type'),
                    'system_date': trx.get('system_date'),
                    'accounting_date': trx.get('accounting_date'),
                    'sender_identity_number': trx.get('sender_identity_number'),
                    'sender_name': trx.get('sender_name'),
                    'sender_branch': trx.get('sender_branch'),
                    'sender_title': trx.get('sender_title'),
                    'sender_iban': trx.get('sender_iban'),
                    'sender_taxno': trx.get('sender_taxno'),
                    'reciever_iban': trx.get('reciever_iban'),
                    'opponent_title': trx.get('opponent_title'),
                    'opponent_iban': trx.get('opponent_iban'),
                    'opponent_taxno': trx.get('opponent_taxno'),
                    'fis_no': trx.get('fis_no'),
                    'payer_tax_no': trx.get('payer_tax_no'),
                    'description': trx.get('description'),
                    'fec_name': trx.get('fec_name'),
                    'amount': float(trx.get('amount', 0.0)),
                    'current_balance': float(trx.get('current_balance', 0.0)),
                    'resource_code': trx.get('resource_code'),
                    'type': trx.get('type'),
                    'note': trx.get('note'),
                    'order': str(trx.get('order')),
                    'created_at': trx.get('created_at'),
                })
            

            

    @api.model
    def action_fetch_vomsis_transactions(self, start_date, end_date):
        if start_date > end_date:
            raise ValidationError("End Date cannot be before Start Date.")
        self._vomsis_fetch_transactions(start_date, end_date)
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('SUCCESS'),
                'message': _('Vomsis işlemleri başarıyla alındı.'),
                'type': 'success',
                'sticky': True,
            }
        }

    