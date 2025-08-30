# -*- coding: utf-8 -*-
################################################################################
#
#    Cybrosys Technologies Pvt. Ltd.
#
#    Copyright (C) 2024-TODAY Cybrosys Technologies(<https://www.cybrosys.com>).
#    Author: Ammu Raj (odoo@cybrosys.com)
#
#    You can modify it under the terms of the GNU AFFERO
#    GENERAL PUBLIC LICENSE (AGPL v3), Version 3.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU AFFERO GENERAL PUBLIC LICENSE (AGPL v3) for more details.
#
#    You should have received a copy of the GNU AFFERO GENERAL PUBLIC LICENSE
#    (AGPL v3) along with this program.
#    If not, see <http://www.gnu.org/licenses/>.
#
################################################################################
import datetime
from odoo import api, fields, models, _
from odoo.exceptions import UserError
from odoo.exceptions import ValidationError
from datetime import timedelta


class FoVisitor(models.Model):
    """The Details of the Visitor"""
    _name = 'fo.visitor'
    _description = 'Fo Visitor'
    _rec_name = 'visitor_id'

    # name = fields.Char(string="Visitor", required=True,
    #                    help='The name of the visitor')

    reference = fields.Char(string="Sequence", default=lambda self: _('New'),
                            help='Sequence number for the visiting')

    visit_image = fields.Binary(string='', attachment=True,
                                help='Picture of the visitor')
    street = fields.Char(string="Street", help='The street from where he come')
    street2 = fields.Char(string="Street2",
                          help='The second street from where he come')
    zip = fields.Char(change_default=True, help='Zip code where he belongs')
    city = fields.Char(string='City', help='The city of the visitor')
    state_id = fields.Many2one("res.country.state", string='State',
                               ondelete='restrict', help='State of visitor')
    country_id = fields.Many2one('res.country', string='Country',
                                 ondelete='restrict',
                                 help='Country of the visitor')
    phone = fields.Char(string="Phone", required=True,
                        help='Phone number of the visitor')
    email = fields.Char(string="Email",
                        help='Email of the visitor')
    proof_id = fields.Many2one('id.proof', string="ID Proof",
                               help='Id proof the visitor')
    id_proof_no = fields.Char(string="ID Number",
                              help='Id proof number of visitor')
    company_info = fields.Char(
        string="Company Name",
        help="Visiting person’s company details"
    )
    visit_count = fields.Integer(compute='_compute_visit_count',
                                 string='# Visits',
                                 required=True, help='The number of times the person visited'
                                                     'office')

    visitor_id = fields.Many2one(
        'visitor.registration',
        string='Visitor Name',
        domain=[('state', '=', 'approved')],
        ondelete='set null',  # <--- This is the key change
        help='Select an approved visitor registration'
    )

    visitor_type = fields.Selection([
        ("vip", "VIP"),
        ("candidate", "Candidate"),
        ("portal_guest", "Portal Guest"),
    ], string="Visitor Type", default="portal_guest", required=True, readonly=True, tracking=True)

    reason_id = fields.Many2one(
        'fo.purpose',
        string='Purpose Of Visit',
        required=True,
        help='Select the purpose of the visit'
    )

    visit_date = fields.Date(
        string="Customer Visit Date",
        required=True,
        default=fields.Date.context_today,  # better than fields.Date.today
        readonly=True,
        store=True,  # must be stored for search/filter to work
        tracking=True,
    )

    department_id = fields.Many2one('hr.department', string="Department", readonly=True)
    visit_date_reg = fields.Date(
        string="Visit Date",
        default=fields.Date.context_today,
        required=True,
        tracking=True,
        readonly=True,
    )

    visitor_name = fields.Char(string="Visitor Name", readonly=True, tracking=True)

    employee_id = fields.Many2one(
        "hr.employee", string="Meeting With", required=True, tracking=True, readonly=True
    )

    visit_month = fields.Integer(string='Visit Month', compute='_compute_visit_month_year', invisible="1", store=True)
    visit_year = fields.Integer(string='Visit Year', compute='_compute_visit_month_year', invisible="1", store=True)

    is_today = fields.Boolean(string='Is Today', compute='_compute_is_today', invisible="1", store=True)
    is_yesterday = fields.Boolean(string='Is Yesterday', compute='_compute_is_yesterday', invisible="1", store=True)
    is_current_week = fields.Boolean(string='Is Current Week', compute='_compute_is_current_week', invisible="1",
                                     store=True)
    is_last_week = fields.Boolean(string='Is Last Week', compute='_compute_is_last_week', invisible="1", store=True)
    is_current_month = fields.Boolean(string='Is Current Month', compute='_compute_is_current_month', invisible="1",
                                      store=True)
    is_last_month = fields.Boolean(string='Is Last Month', compute='_compute_is_last_month', invisible="1", store=True)

    @api.depends('visit_date')
    def _compute_visit_month_year(self):
        for rec in self:
            if rec.visit_date:
                visit_date = fields.Date.from_string(rec.visit_date)
                rec.visit_month = visit_date.month
                rec.visit_year = visit_date.year
            else:
                rec.visit_month = False
                rec.visit_year = False

    @api.depends('visit_date')
    def _compute_is_today(self):
        today = fields.Date.context_today(self)
        for rec in self:
            if rec.visit_date:
                visit_date = fields.Date.from_string(rec.visit_date)
                rec.is_today = (visit_date == today)
            else:
                rec.is_today = False

    @api.depends('visit_date')
    def _compute_is_yesterday(self):
        today = fields.Date.context_today(self)
        yesterday = today - timedelta(days=1)
        for rec in self:
            if rec.visit_date:
                visit_date = fields.Date.from_string(rec.visit_date)
                rec.is_yesterday = (visit_date == yesterday)
            else:
                rec.is_yesterday = False

    @api.depends('visit_date')
    def _compute_is_current_week(self):
        today = fields.Date.context_today(self)
        start_week = today - timedelta(days=today.weekday())  # Monday
        end_week = start_week + timedelta(days=6)  # Sunday
        for rec in self:
            if rec.visit_date:
                visit_date = fields.Date.from_string(rec.visit_date)
                rec.is_current_week = (start_week <= visit_date <= end_week)
            else:
                rec.is_current_week = False

    @api.depends('visit_date')
    def _compute_is_last_week(self):
        today = fields.Date.context_today(self)
        start_current_week = today - timedelta(days=today.weekday())
        start_last_week = start_current_week - timedelta(days=7)
        end_last_week = start_current_week - timedelta(days=1)
        for rec in self:
            if rec.visit_date:
                visit_date = fields.Date.from_string(rec.visit_date)
                rec.is_last_week = (start_last_week <= visit_date <= end_last_week)
            else:
                rec.is_last_week = False

    @api.depends('visit_date')
    def _compute_is_current_month(self):
        today = fields.Date.context_today(self)
        start_month = today.replace(day=1)
        # Get the first day of the next month
        if start_month.month == 12:
            next_month = start_month.replace(year=start_month.year + 1, month=1, day=1)
        else:
            next_month = start_month.replace(month=start_month.month + 1, day=1)
        end_month = next_month - timedelta(days=1)
        for rec in self:
            if rec.visit_date:
                visit_date = fields.Date.from_string(rec.visit_date)
                rec.is_current_month = (start_month <= visit_date <= end_month)
            else:
                rec.is_current_month = False

    @api.depends('visit_date')
    def _compute_is_last_month(self):
        today = fields.Date.context_today(self)
        start_current_month = today.replace(day=1)
        # Calculate last month start
        if start_current_month.month == 1:
            start_last_month = start_current_month.replace(year=start_current_month.year - 1, month=12, day=1)
        else:
            start_last_month = start_current_month.replace(month=start_current_month.month - 1, day=1)
        end_last_month = start_current_month - timedelta(days=1)
        for rec in self:
            if rec.visit_date:
                visit_date = fields.Date.from_string(rec.visit_date)
                rec.is_last_month = (start_last_month <= visit_date <= end_last_month)
            else:
                rec.is_last_month = False

    @api.model_create_multi
    def create(self, vals_list):
        """Creating sequence for fo.visitor reference"""
        for vals in vals_list:
            if not vals.get('reference') or vals['reference'] == 'New':
                vals['reference'] = self.env['ir.sequence'].next_by_code(
                    'fo.visitor'
                ) or 'New'
        return super().create(vals_list)

    _sql_constraints = [
        ('field_uniq_email_and_id_proof', 'unique (email,proof_id)',
         "Please give the correct data!")]

    def _compute_visit_count(self):
        """Will compute the number of times a persone visited the office"""
        data = self.env['fo.visit'].search(
            [('visitor_id', 'in', self.ids), ('state', '!=', 'cancel')]).ids
        self.visit_count = len(data)
