from odoo import models, fields

class ResPartner(models.Model):
    _inherit = 'res.partner'

    musteri_tipi = fields.Selection([
        ('bireysel', 'Bireysel'),
        ('kurumsal', 'Kurumsal'),
        ('dogrudantemin', 'Doğrudan Temin'),
         ('test', 'Test')
    ], string='Müşteri Tipi')

