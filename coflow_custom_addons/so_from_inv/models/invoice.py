from odoo import models, fields, api, _, exceptions
from dateutil.relativedelta import relativedelta

class SaleOrder(models.Model):
    _inherit = 'sale.order'

    @api.depends('order_line.invoice_lines')
    def _get_invoiced(self):
        # The invoice_ids are obtained thanks to the invoice lines of the SO
        # lines, and we also search for possible refunds created directly from
        # existing invoices. This is necessary since such a refund is not
        # directly linked to the SO.
        for order in self:
            invoices = order.order_line.invoice_lines.move_id.filtered(lambda r: r.move_type in ('out_invoice', 'out_refund', 'in_invoice', 'in_refund'))
            order.invoice_ids = invoices
            order.invoice_count = len(invoices)


class AccountInvoice(models.Model):
    _inherit = 'account.move'

    sale_id = fields.Many2one('sale.order', store=False, readonly=True,
        string='Sale Order',
        help="Auto-complete from a past sale order.")


    def action_view_sale_order(self):
        sale = self.env['sale.order'].search([('order_line.invoice_lines','in', self.invoice_line_ids.ids)])
        if not sale:
            return self.create_so_btn()
        

        action = self.env.ref('sale.action_quotations_with_onboarding').read()[0]
        action['views'] = [(self.env.ref('sale.view_order_form').id, 'form')]
        action['res_id'] = sale and sale.id 

        return action

    def create_so_btn(self):
        self.ensure_one()
        sale = self.env['sale.order'].search([('order_line.invoice_lines','in', self.invoice_line_ids.ids)])
        if sale:
            return self.action_view_sale_order()
        so_obj = self.env['sale.order']
        
        # fiscal_position_id = self.env['account.fiscal.position'].sudo().with_context(company_id=self.company_id.id).get_fiscal_position(self.partner_id.id)
        sale_order = so_obj.create( {
            'partner_id': self.partner_id.id,
            'currency_id': self.partner_id.currency_id.id or self.env.user.company_id.currency_id.id or False,
            'payment_term_id': self.partner_id.property_payment_term_id.id or False,
            # 'fiscal_position_id': fiscal_position_id or False,
            'origin': self.name,
            'company_id': self.company_id.id or False,
            'date_order': self.invoice_date or fields.Date.today(),
            'create_date':self.create_date,
            'expected_date':self.invoice_date,
            'validity_date':self.invoice_date,
        })

        for line in self.invoice_line_ids:
            
            # sale_qty_uom = line.product_uom._compute_quantity(line.quantity, line.product_id.uom_so_id)

            
            fpos = sale_order.fiscal_position_id
            taxes = fpos.map_tax(line.product_id.supplier_taxes_id) if fpos else line.product_id.supplier_taxes_id
            if taxes:
                taxes = taxes.filtered(lambda t: t.company_id.id == self.company_id.id)

            name = '[%s] %s' % (line.product_id.default_code, line.product_id.display_name)
            # if product_in_supplier_lang.description_sale:
            #     name += '\n' + product_in_supplier_lang.description_sale

            so_order_line = self.env['sale.order.line'].create( {
                'name': line.name,
                'product_uom_qty': line.quantity,
                'product_id': line.product_id.id,
                'product_uom': line.product_id.uom_id.id,
                'price_unit':  line.price_unit ,#line.product_id.lst_price,
                'order_id' : sale_order.id,
                'tax_id': line.tax_ids, #[(6, 0, taxes.ids)],
            })
            so_order_line.invoice_lines = line
        # self.sale_id = sale_order.id
        # sale_order.invoice_ids = self
        result = self.env.ref('sale.action_quotations_with_onboarding').read()[0]
        res = self.env.ref('sale.view_order_form', False)
        result['views'] = [(res and res.id or False, 'form')]
        result['res_id'] = sale_order.id or False

        return result