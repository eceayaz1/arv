# -*- coding: utf-8 -*-
# Copyright (C) Softhealer Technologies.
from odoo import models, fields


class ResCompany(models.Model):
    _inherit = 'res.company'

    unpaid_reminder = fields.Boolean("Email Notification ?")
    notify_on = fields.Selection([('inv_date', 'Invoice Date'), ('due_date', 'Due Date')],
                                 default='due_date', string="Send Email Notification on")
