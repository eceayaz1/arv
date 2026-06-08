from odoo import models, fields, api


class AccountInvoice(models.Model):
    _inherit = 'account.move'
    
    def create_multi_so(self):

        for invoice in self:
            if invoice.partner_id:
                invoice.create_so_btn()

        return 