from odoo import _, fields, models
from odoo.exceptions import UserError


class ResPartner(models.Model):
    _inherit = "res.partner"

    coflow_account_type = fields.Selection(
        selection=[
            ("particulier", "Particulier"),
            ("zakelijk", "Zakelijk"),
        ],
        string="Account Type",
    )
    coflow_signup_status = fields.Selection(
        selection=[
            ("pending", "Pending Approval"),
            ("approved", "Approved"),
        ],
        string="Signup Approval",
    )
    coflow_first_name = fields.Char(string="First Name")
    coflow_middle_name = fields.Char(string="Middle Name")
    coflow_last_name = fields.Char(string="Last Name")
    coflow_company_name = fields.Char(string="Company Name")
    coflow_kvk_number = fields.Char(string="KvK Number")
    coflow_btw_number = fields.Char(string="BTW Number")
    coflow_business_type = fields.Selection(
        selection=[
            ("eindgebruiker", "Eindgebruiker"),
            ("grootverbruiker", "Grootverbruiker"),
            ("wederverkoper", "Wederverkoper"),
        ],
        string="Business Type",
    )
    coflow_street_name = fields.Char(string="Street Name")
    coflow_house_number = fields.Char(string="House Number")
    coflow_house_number_addition = fields.Char(string="House Number Addition")
    coflow_has_different_shipping = fields.Boolean(string="Has Different Shipping Address")
    coflow_newsletter_opt_in = fields.Boolean(string="Newsletter Opt-in")

    def _get_coflow_pricing_segment(self):
        self.ensure_one()
        partner = self.commercial_partner_id
        if partner.coflow_account_type == "zakelijk":
            return partner.coflow_business_type or "eindgebruiker"
        return partner.coflow_account_type or "particulier"

    def _get_coflow_pricelist_from_website(self, website=None, account_type=None):
        self.ensure_one()
        website = website or self.env["website"].get_current_website()
        account_type = account_type or self.coflow_account_type
        if not website or not account_type:
            return self.env["product.pricelist"]
        if account_type == "zakelijk":
            return website.coflow_zakelijk_pricelist_id
        if account_type == "particulier":
            return website.coflow_particulier_pricelist_id
        return self.env["product.pricelist"]

    def _assign_coflow_account_pricelist(self, website=None, force=False):
        for partner in self:
            if partner.specific_property_product_pricelist and not force:
                continue
            pricelist = partner._get_coflow_pricelist_from_website(website=website)
            if not pricelist:
                continue
            if force or not partner.property_product_pricelist:
                partner.with_context(active_test=False).sudo().write({
                    "property_product_pricelist": pricelist.id,
                })

    def _get_signup_request_user(self):
        self.ensure_one()
        partner = self.with_context(active_test=False)
        candidates = (
            partner.user_ids
            | partner.child_ids.mapped("user_ids")
            | partner.commercial_partner_id.user_ids
            | partner.commercial_partner_id.child_ids.mapped("user_ids")
        )
        if not candidates:
            candidates = self.env["res.users"].sudo().with_context(active_test=False).search([
                ("partner_id", "child_of", self.commercial_partner_id.id),
                ("share", "=", True),
            ], limit=1)
        return candidates[:1]

    def _get_signup_email_from(self, user=False):
        self.ensure_one()
        company = self.company_id or user.company_id or self.env.company
        fallback = (
            company.email_formatted
            or user.email_formatted
            or self.env["ir.config_parameter"].sudo().get_param("mail.default.from")
            or self.env["ir.config_parameter"].sudo().get_param("email_from")
        )
        return fallback or False

    def _notify_business_signup_admins(self, user):
        self.ensure_one()
        admin_users = self.env.ref("base.group_system").users.filtered(
            lambda admin: admin.active and not admin.share
        )
        if not admin_users:
            return False

        base_url = self.get_base_url()
        partner_link = "%s/odoo/action-contacts.action_contacts?active_id=%s&model=res.partner&view_type=form" % (
            base_url, self.id
        )
        todo_activity = self.env.ref("mail.mail_activity_data_todo", raise_if_not_found=False)
        if todo_activity:
            model_id = self.env["ir.model"].sudo()._get_id("res.partner")
            activity_summary = _("Zakelijke signup aanvraag")
            activity_note = _(
                "Nieuwe zakelijke signup aanvraag ontvangen van %(name)s (%(email)s).<br/><a href=\"%(link)s\">Open aanvraag in Odoo</a>"
            ) % {
                "name": self.name or "-",
                "email": user.login or user.email or self.email or "-",
                "link": partner_link,
            }
            activity_vals_list = [
                {
                    "activity_type_id": todo_activity.id,
                    "res_model_id": model_id,
                    "res_id": self.id,
                    "user_id": admin.id,
                    "summary": activity_summary,
                    "note": activity_note,
                    "date_deadline": fields.Date.today(),
                }
                for admin in admin_users
            ]
            self.env["mail.activity"].sudo().with_context(
                mail_activity_quick_update=True,
                mail_create_nolog=True,
                mail_create_nosubscribe=True,
                mail_notify_force_send=False,
            ).create(activity_vals_list)
        return True

    def _create_signup_request_user(self):
        self.ensure_one()
        login = (self.email or "").strip()
        if not login:
            raise UserError(_("The signup request partner has no email address."))

        existing_user = self.env["res.users"].sudo().with_context(active_test=False).search([
            "|",
            ("login", "=", login),
            ("email", "=", login),
        ], limit=1)
        if existing_user:
            if existing_user.partner_id != self:
                existing_user.sudo().write({"partner_id": self.id})
            return existing_user

        values = {
            "login": login,
            "email": login,
            "name": self.name or login,
            "partner_id": self.id,
        }
        if self.company_id:
            values["company_id"] = self.company_id.id
            values["company_ids"] = [(6, 0, [self.company_id.id])]
        return self.env["res.users"].sudo()._create_user_from_template(values)

    def action_approve_business_signup(self):
        self.ensure_one()
        user = self._get_signup_request_user()
        if self.coflow_account_type != "zakelijk":
            raise UserError(_("Only business signup requests can be approved from here."))
        if not user:
            user = self._create_signup_request_user()
        if self.coflow_signup_status == "approved" and user.active:
            raise UserError(_("This signup request is already approved."))

        user.sudo().write({"active": True})
        user.partner_id.sudo().signup_prepare(signup_type="signup")
        self.sudo().write({"coflow_signup_status": "approved"})
        self._assign_coflow_account_pricelist(force=True)

        recipient_email = (user.email or user.login or self.email or "").strip()
        partner_updates = {}
        user_updates = {}
        if recipient_email and user.email != recipient_email:
            user_updates["email"] = recipient_email
        if recipient_email and user.partner_id.email != recipient_email:
            partner_updates["email"] = recipient_email
        if user_updates:
            user.sudo().write(user_updates)
        if partner_updates:
            user.partner_id.sudo().write(partner_updates)

        template = self.env.ref("coflow_signup_profile.mail_template_signup_approved", raise_if_not_found=False)
        if template:
            email_values = {}
            if recipient_email:
                email_values["email_to"] = recipient_email
            email_from = self._get_signup_email_from(user)
            if email_from:
                email_values["email_from"] = email_from
            template.sudo().send_mail(user.id, force_send=True, email_values=email_values)
        return True
