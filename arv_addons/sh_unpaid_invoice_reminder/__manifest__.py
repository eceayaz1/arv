# -*- coding: utf-8 -*-
# Part of Softhealer Technologies.
{
    "name": "Unpaid Invoice Auto Email",
    "author": "Softhealer Technologies",
    "website": "https://www.softhealer.com",
    "support": "support@softhealer.com",
    "license": "OPL-1",
    "category": "Accounting",
    "summary": """Customer Follow Up Customer Payment Follow Up Customer Followup Customer Payment Followup Send Unpaid Invoice Reminders Send Payment Reminders Send Customer Payment Reminders  Automatic Reminders for Unpaid Invoices Auto Reminder for Unpaid Invoices Automatic Reminder for Unpaid Invoices Due Invoices Alert Due Invoice Alert Due Invoice Reminders Customer Reminder Partner Follow Up Email Follow Up Notifications Unpaid Invoices Notifications Unpaid Customer Invoices Notifications unpaid invoice reminder module unpaid payment automatic mail unpaid invoice notifier app unpaid payment alert odoo unpaid bill reminder unpaid bills reminder pending invoice reminder pending bill reminder""",
    "description": """
This module is useful to send a reminder to the customer for unpaid invoices.
Here you can send email notification for an unpaid invoice.
Easy to set unpaid invoices due day reminders before/after days.
for example, you can send reminders to the customer
before 3 days of the due date of the invoice.
You can easily create a reminder as you want.
You can set a reminder as a manually or using a cron job.
You can see reminder history as well in the mail.
After enable "Don"t Send Unpaid Email Notification" you can stop
sending an email of the unpaid invoice to the particular customer.
""",
    "version": "18.0.1.0.0",
    "depends": ["account"],
    "data": [
        "security/sh_unpaid_remainder_security.xml",
        "security/ir.model.access.csv",
        "data/ir_cron_data.xml",
        "data/mail_template_data.xml",
        "views/sh_unpaid_remainder_config_views.xml",
        "views/res_config_settings_views.xml",
        "views/account_move_views.xml",
        "views/res_company_views.xml",
        "views/res_partner_views.xml",
    ],
    "images": ["static/description/background.png", ],
    "auto_install": False,
    "application": True,
    "installable": True,
    "price": 20,
    "currency": "EUR"
}
