# -*- coding: utf-8 -*-
# Copyright (C) Softhealer Technologies.
from odoo import models, fields


class ResConfigSetting(models.TransientModel):
    _inherit = 'res.config.settings'

    unpaid_reminder = fields.Boolean(
        string="Email Notification ?", related='company_id.unpaid_reminder', readonly=False)

    notify_on = fields.Selection(default=lambda self: self.env.user.company_id.notify_on,
                                 string="Send Email Notification on", related="company_id.notify_on", readonly=False)

    def action_set_remainder(self):
        return{
            'name': 'Invoice Due Reminder',
            'res_model': 'sh.unpaid.remainder.config',
            'type': 'ir.actions.act_window',
            'view_mode': 'list,form',
            'target': 'current',
        }
