# -*- coding: utf-8 -*-

from odoo import api, fields, models
from odoo.exceptions import ValidationError


class CoflowOrderList(models.Model):
    _name = "coflow.order.list"
    _description = "Coflow Order List"
    _order = "create_date desc, id desc"

    name = fields.Char(required=True)
    partner_id = fields.Many2one("res.partner", required=True, index=True, ondelete="cascade")
    website_id = fields.Many2one("website", required=True, index=True, ondelete="cascade")
    active = fields.Boolean(default=True)
    line_ids = fields.One2many("coflow.order.list.line", "list_id", string="Lines")
    line_count = fields.Integer(compute="_compute_line_count")

    _sql_constraints = [
        ("coflow_order_list_name_partner_uniq", "unique(name, partner_id, website_id)", "This list name already exists."),
    ]

    @api.depends("line_ids")
    def _compute_line_count(self):
        for record in self:
            record.line_count = len(record.line_ids)

    @api.constrains("name")
    def _check_name(self):
        for record in self:
            if not record.name or not record.name.strip():
                raise ValidationError("List name is required.")

    def add_product(self, product, quantity=1):
        self.ensure_one()
        quantity = max(float(quantity or 1), 1.0)
        line = self.line_ids.filtered(lambda rec: rec.product_tmpl_id == product)[:1]
        if line:
            line.quantity += quantity
        else:
            self.env["coflow.order.list.line"].create({
                "list_id": self.id,
                "product_tmpl_id": product.id,
                "quantity": quantity,
            })


class CoflowOrderListLine(models.Model):
    _name = "coflow.order.list.line"
    _description = "Coflow Order List Line"
    _order = "id desc"

    list_id = fields.Many2one("coflow.order.list", required=True, ondelete="cascade")
    product_tmpl_id = fields.Many2one("product.template", required=True, ondelete="cascade")
    quantity = fields.Float(default=1.0, required=True)
    partner_id = fields.Many2one(related="list_id.partner_id", store=True, index=True)
    website_id = fields.Many2one(related="list_id.website_id", store=True, index=True)

    _sql_constraints = [
        ("coflow_order_list_line_product_uniq", "unique(list_id, product_tmpl_id)", "This product is already in the list."),
    ]

    @api.constrains("quantity")
    def _check_quantity(self):
        for record in self:
            if record.quantity <= 0:
                raise ValidationError("Quantity must be greater than zero.")
