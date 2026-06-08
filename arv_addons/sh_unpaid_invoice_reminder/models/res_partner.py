# -*- coding: utf-8 -*-
# Copyright (C) Softhealer Technologies.
from odoo import fields, models


class ResPartner(models.Model):
    _inherit = "res.partner"

    sh_no_mail = fields.Boolean("Don't Send Unpaid Email Notification")
