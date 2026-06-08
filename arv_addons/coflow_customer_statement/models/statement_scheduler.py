# -*- coding: utf-8 -*-
import base64
import logging
from datetime import date, datetime, timedelta

from odoo import api, models

_logger = logging.getLogger(__name__)

_TOKEN_MAP = {
    '[[partner_name]]': lambda ctx: ctx['partner_name'],
    '[[company_name]]': lambda ctx: ctx['company_name'],
    '[[overdue_days]]': lambda ctx: str(ctx['overdue_days']),
    '[[overdue_amount]]': lambda ctx: ctx['overdue_amount_str'],
    '[[currency]]': lambda ctx: ctx['currency'],
    '[[overdue_table]]': lambda ctx: ctx['overdue_table'],
}


def _replace_tokens(text, ctx):
    if not text:
        return text
    for token, fn in _TOKEN_MAP.items():
        if token in text:
            text = text.replace(token, fn(ctx))
    return text


class StatementSchedulerMixin(models.AbstractModel):
    """Haftalık ekstre ve follow-up gönderim mantığı.

    StatementConfig (concrete model) bu mixin'i inherit eder.
    Cron job'lar coflow.statement.config modeline bağlanır.
    """
    _name = 'coflow.statement.scheduler.mixin'
    _description = 'Ekstre Zamanlayıcı Mixin'

    # ─────────────────────────────────────────────────────────────
    # CRON entry points — override edilmez; StatementConfig üzerinde çalışır
    # ─────────────────────────────────────────────────────────────

    @api.model
    def action_send_weekly_statements(self):
        """Cron: Tüm şirketler için haftalık ekstre gönderir."""
        today = date.today()
        today_weekday = str(today.weekday())  # '0'=Pzt, '4'=Cum

        for company in self.env['res.company'].sudo().search([]):
            config = self.env['coflow.statement.config'].sudo()._get_or_create_config(company)
            if not config.weekly_statement_active:
                continue
            if config.weekly_day != today_weekday:
                continue
            _logger.info('[WeeklyStatement] %s için gönderim başlıyor', company.name)
            config._send_weekly_for_company(company, today)

    @api.model
    def action_send_followup_reminders(self):
        """Cron: Tüm şirketler için follow-up hatırlatmaları gönderir."""
        for company in self.env['res.company'].sudo().search([]):
            config = self.env['coflow.statement.config'].sudo()._get_or_create_config(company)
            if not config.followup_active:
                continue
            _logger.info('[FollowUp] %s için follow-up işlemi başlıyor', company.name)
            config._process_followup_for_company(company)

    # ─────────────────────────────────────────────────────────────
    # Haftalık gönderim
    # ─────────────────────────────────────────────────────────────

    def _send_weekly_for_company(self, company, today):
        """Belirli şirket için haftalık ekstre gönderir. self = config kaydı."""
        months = max(self.statement_months or 1, 1)
        date_to = today
        date_from = (today.replace(day=1) - timedelta(days=30 * (months - 1))).replace(day=1)

        partners = self._get_eligible_partners(company)
        Wizard = self.env['coflow.customer.statement.wizard'].sudo()
        Report = self.env['ir.actions.report'].sudo()
        Log = self.env['coflow.statement.log'].sudo()

        for partner in partners:
            try:
                balance = self._get_partner_receivable_balance(partner, company)
                if self.only_debtors and balance <= 0:
                    continue
                if self.min_balance and abs(balance) < self.min_balance:
                    continue

                wizard = Wizard.with_company(company).create({
                    'company_id': company.id,
                    'partner_ids': [(6, 0, [partner.id])],
                    'date_from': date_from,
                    'date_to': date_to,
                    'move_state_filter': 'posted',
                    'include_payments': True,
                    'include_initial_balance': True,
                    'statement_type': 'customer',
                })

                lang = partner.lang or 'tr_TR'
                pdf_content, _ = Report.with_context(lang=lang)._render_qweb_pdf(
                    'coflow_customer_statement.action_report_customer_statement',
                    wizard.with_context(lang=lang).ids,
                    data={'wizard_id': wizard.id},
                )

                filename = 'Musteri_Ekstresi_{p}_{f}_{t}.pdf'.format(
                    p=partner.name[:30], f=date_from, t=date_to,
                )
                attachment = self.env['ir.attachment'].sudo().create({
                    'name': filename,
                    'type': 'binary',
                    'datas': base64.b64encode(pdf_content),
                    'res_model': 'res.partner',
                    'res_id': partner.id,
                    'mimetype': 'application/pdf',
                })

                self._dispatch_statement_email(partner, company, attachment, date_from, date_to, wizard, lang)

                Log.create({
                    'partner_id': partner.id,
                    'company_id': company.id,
                    'send_date': datetime.now(),
                    'log_type': 'weekly_statement',
                    'state': 'sent',
                    'email_to': partner.email,
                    'net_balance': balance,
                })
                wizard.unlink()

            except Exception as exc:
                _logger.error('[WeeklyStatement] %s hatası: %s', partner.name, exc, exc_info=True)
                Log.create({
                    'partner_id': partner.id,
                    'company_id': company.id,
                    'send_date': datetime.now(),
                    'log_type': 'weekly_statement',
                    'state': 'error',
                    'error_message': str(exc),
                    'email_to': partner.email or '',
                })

    def _dispatch_statement_email(self, partner, company, attachment, date_from, date_to, wizard, lang):
        """Haftalık ekstre mailini gönderir (template varsa onu kullan)."""
        if self.statement_email_template_id:
            self.statement_email_template_id.with_context(lang=lang).send_mail(
                wizard.id,
                email_values={
                    'email_to': partner.email,
                    'email_from': company.email or self.env.user.email,
                    'attachment_ids': [(4, attachment.id)],
                },
                force_send=False,
            )
            return

        is_tr = (lang or '').startswith('tr')
        if is_tr:
            subject = 'Müşteri Ekstresi - {c} ({f} / {t})'.format(
                c=company.name, f=date_from, t=date_to)
            body = (
                '<p>Sayın <strong>{p}</strong>,</p>'
                '<p>{f} - {t} dönemine ait müşteri ekstreteniz ekte yer almaktadır.</p>'
                '<p>Herhangi bir sorunuz için lütfen bizimle iletişime geçiniz.</p>'
                '<p>Saygılarımızla,<br/><strong>{c}</strong></p>'
            ).format(p=partner.name, c=company.name, f=date_from, t=date_to)
        else:
            subject = 'Customer Statement - {c} ({f} / {t})'.format(
                c=company.name, f=date_from, t=date_to)
            body = (
                '<p>Dear <strong>{p}</strong>,</p>'
                '<p>Please find your statement ({f} - {t}) attached.</p>'
                '<p>Please contact us if you have any questions.</p>'
                '<p>Best regards,<br/><strong>{c}</strong></p>'
            ).format(p=partner.name, c=company.name, f=date_from, t=date_to)

        self.env['mail.mail'].sudo().create({
            'subject': subject,
            'body_html': body,
            'email_to': partner.email,
            'email_from': company.email or self.env.user.email,
            'attachment_ids': [(4, attachment.id)],
            'auto_delete': False,
        })

    # ─────────────────────────────────────────────────────────────
    # Follow-up
    # ─────────────────────────────────────────────────────────────

    def _process_followup_for_company(self, company):
        """Follow-up hatırlatmalarını işler. self = config kaydı."""
        levels = self.env['coflow.statement.followup.level'].sudo().search([
            ('active', '=', True),
            ('auto_send', '=', True),
            '|', ('company_id', '=', company.id), ('company_id', '=', False),
        ], order='delay_days asc')

        if not levels:
            return

        Log = self.env['coflow.statement.log'].sudo()
        partners = self._get_eligible_partners(company)

        for partner in partners:
            try:
                overdue = self._get_partner_overdue_data(partner, company)
                if not overdue['lines']:
                    continue

                max_days = overdue['max_overdue_days']
                applicable = None
                for lvl in levels:
                    if lvl.delay_days <= max_days:
                        applicable = lvl

                if not applicable:
                    continue

                already_sent = Log.search_count([
                    ('partner_id', '=', partner.id),
                    ('company_id', '=', company.id),
                    ('log_type', '=', 'followup'),
                    ('followup_level_id', '=', applicable.id),
                    ('state', '=', 'sent'),
                    ('send_date', '>=', datetime.now() - timedelta(days=6)),
                ])
                if already_sent:
                    continue

                self._send_followup_email(partner, company, applicable, overdue)

                Log.create({
                    'partner_id': partner.id,
                    'company_id': company.id,
                    'send_date': datetime.now(),
                    'log_type': 'followup',
                    'followup_level_id': applicable.id,
                    'followup_days': max_days,
                    'state': 'sent',
                    'email_to': partner.email,
                    'overdue_amount': overdue['total_overdue'],
                })
                partner.sudo().write({
                    'last_followup_date': date.today(),
                    'last_followup_level_id': applicable.id,
                })

            except Exception as exc:
                _logger.error('[FollowUp] %s hatası: %s', partner.name, exc, exc_info=True)
                Log.create({
                    'partner_id': partner.id,
                    'company_id': company.id,
                    'send_date': datetime.now(),
                    'log_type': 'followup',
                    'state': 'error',
                    'error_message': str(exc),
                    'email_to': partner.email or '',
                })

    def _send_followup_email(self, partner, company, level, overdue):
        lang = partner.lang or 'tr_TR'
        currency = company.currency_id
        overdue_table = self._build_overdue_table(overdue['lines'], currency)
        ctx = {
            'partner_name': partner.name,
            'company_name': company.name,
            'overdue_days': overdue['max_overdue_days'],
            'overdue_amount_str': '{} {:,.2f}'.format(currency.symbol, overdue['total_overdue']),
            'currency': currency.symbol,
            'overdue_table': overdue_table,
        }

        if level.template_id:
            subject = _replace_tokens(level.email_subject or '', ctx) or level.template_id.subject
            level.template_id.with_context(lang=lang).send_mail(
                partner.id,
                email_values={
                    'subject': subject,
                    'email_from': company.email or self.env.user.email,
                },
                force_send=False,
            )
            return

        if level.body_html:
            body = _replace_tokens(level.body_html, ctx)
            subject = _replace_tokens(
                level.email_subject or '[[company_name]] - Vadesi Geçmiş Bakiye', ctx)
        else:
            body = self._build_default_followup_body(
                partner, company, level, overdue, overdue_table, currency, lang)
            subject = _replace_tokens(
                level.email_subject or '[[company_name]] - Vadesi Geçmiş Bakiye Hatırlatması', ctx)

        self.env['mail.mail'].sudo().create({
            'subject': subject,
            'body_html': body,
            'email_to': partner.email,
            'email_from': company.email or self.env.user.email,
            'auto_delete': False,
        })

    def _build_overdue_table(self, lines, currency):
        rows = ''
        for line in lines:
            rows += (
                '<tr>'
                '<td style="padding:6px;border:1px solid #ddd;">{doc}</td>'
                '<td style="padding:6px;border:1px solid #ddd;">{due}</td>'
                '<td style="padding:6px;border:1px solid #ddd;text-align:center;">{days}</td>'
                '<td style="padding:6px;border:1px solid #ddd;text-align:right;">{sym} {amt:,.2f}</td>'
                '</tr>'
            ).format(
                doc=line['move_name'],
                due=line['due_date'],
                days=line['days_overdue'],
                sym=currency.symbol,
                amt=line['amount'],
            )
        return rows

    def _build_default_followup_body(self, partner, company, level, overdue, overdue_table, currency, lang):
        total = overdue['total_overdue']
        max_days = overdue['max_overdue_days']
        is_tr = (lang or '').startswith('tr')
        header_bg = '#c0392b' if max_days >= 30 else ('#e67e22' if max_days >= 14 else '#2c3e50')

        if is_tr:
            rows_header = (
                '<th style="padding:8px;border:1px solid #ddd;text-align:left;">Belge No</th>'
                '<th style="padding:8px;border:1px solid #ddd;text-align:left;">Vade Tarihi</th>'
                '<th style="padding:8px;border:1px solid #ddd;text-align:center;">Gecikme (Gün)</th>'
                '<th style="padding:8px;border:1px solid #ddd;text-align:right;">Kalan Tutar</th>'
            )
            return (
                '<div style="font-family:Arial,sans-serif;max-width:700px;margin:0 auto;">'
                '<div style="background:{hbg};color:white;padding:20px;text-align:center;">'
                '<h2 style="margin:0;">{co}</h2>'
                '<p style="margin:5px 0 0 0;font-size:14px;">{lvl}</p>'
                '</div><div style="padding:25px;">'
                '<p>Sayın <strong>{pn}</strong>,</p>'
                '<p>Hesabınızda vadesi geçmiş borç bulunmaktadır.</p>'
                '<div style="background:#fff3cd;border:1px solid #ffc107;border-radius:4px;padding:15px;margin:15px 0;">'
                '<strong>Toplam Vadesi Geçmiş: {sym} {total:,.2f}</strong><br/>'
                '<span>Maksimum Gecikme: {days} gün</span>'
                '</div>'
                '<table style="width:100%;border-collapse:collapse;margin-top:15px;">'
                '<thead><tr style="background:#f5f5f5;">{rh}</tr></thead>'
                '<tbody>{rows}</tbody></table>'
                '<p style="margin-top:20px;">Lütfen en kısa sürede ödemenizi gerçekleştiriniz.</p>'
                '<p>Saygılarımızla,<br/><strong>{co}</strong></p>'
                '</div></div>'
            ).format(
                hbg=header_bg, co=company.name, lvl=level.name,
                pn=partner.name, sym=currency.symbol, total=total,
                days=max_days, rh=rows_header, rows=overdue_table,
            )
        else:
            rows_header = (
                '<th style="padding:8px;border:1px solid #ddd;text-align:left;">Document</th>'
                '<th style="padding:8px;border:1px solid #ddd;text-align:left;">Due Date</th>'
                '<th style="padding:8px;border:1px solid #ddd;text-align:center;">Days Overdue</th>'
                '<th style="padding:8px;border:1px solid #ddd;text-align:right;">Amount Due</th>'
            )
            return (
                '<div style="font-family:Arial,sans-serif;max-width:700px;margin:0 auto;">'
                '<div style="background:{hbg};color:white;padding:20px;text-align:center;">'
                '<h2 style="margin:0;">{co}</h2>'
                '<p style="margin:5px 0 0 0;font-size:14px;">{lvl}</p>'
                '</div><div style="padding:25px;">'
                '<p>Dear <strong>{pn}</strong>,</p>'
                '<p>This is a reminder that your account has overdue balances.</p>'
                '<div style="background:#fff3cd;border:1px solid #ffc107;border-radius:4px;padding:15px;margin:15px 0;">'
                '<strong>Total Overdue: {sym} {total:,.2f}</strong><br/>'
                '<span>Maximum Overdue: {days} days</span>'
                '</div>'
                '<table style="width:100%;border-collapse:collapse;margin-top:15px;">'
                '<thead><tr style="background:#f5f5f5;">{rh}</tr></thead>'
                '<tbody>{rows}</tbody></table>'
                '<p style="margin-top:20px;">Please arrange payment at your earliest convenience.</p>'
                '<p>Best regards,<br/><strong>{co}</strong></p>'
                '</div></div>'
            ).format(
                hbg=header_bg, co=company.name, lvl=level.name,
                pn=partner.name, sym=currency.symbol, total=total,
                days=max_days, rh=rows_header, rows=overdue_table,
            )

    # ─────────────────────────────────────────────────────────────
    # Yardımcı metodlar
    # ─────────────────────────────────────────────────────────────

    def _get_eligible_partners(self, company):
        return self.env['res.partner'].sudo().with_company(company).search([
            ('customer_rank', '>', 0),
            ('statement_opt_out', '=', False),
            ('email', '!=', False),
            ('email', '!=', ''),
            ('active', '=', True),
        ])

    def _get_partner_receivable_balance(self, partner, company):
        lines = self.env['account.move.line'].sudo().search([
            ('company_id', '=', company.id),
            ('partner_id', '=', partner.id),
            ('account_id.account_type', '=', 'asset_receivable'),
            ('parent_state', '=', 'posted'),
        ])
        return sum(lines.mapped('balance'))

    def _get_partner_overdue_data(self, partner, company):
        today = date.today()
        lines = self.env['account.move.line'].sudo().search([
            ('company_id', '=', company.id),
            ('partner_id', '=', partner.id),
            ('account_id.account_type', '=', 'asset_receivable'),
            ('parent_state', '=', 'posted'),
            ('amount_residual', '>', 0),
        ])
        overdue_lines = []
        max_overdue_days = 0
        total_overdue = 0.0
        for ml in lines:
            due_date = ml.date_maturity or ml.date
            days_overdue = (today - due_date).days
            if days_overdue > 0:
                overdue_lines.append({
                    'days_overdue': days_overdue,
                    'amount': ml.amount_residual,
                    'due_date': str(due_date),
                    'move_name': ml.move_id.name or '',
                })
                total_overdue += ml.amount_residual
                if days_overdue > max_overdue_days:
                    max_overdue_days = days_overdue
        return {
            'lines': overdue_lines,
            'total_overdue': total_overdue,
            'max_overdue_days': max_overdue_days,
        }
