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


class FoVisit(models.Model):
    """Manages the details of visitors to the Office"""
    _name = 'fo.visit'
    _inherit = ['mail.thread']
    _description = 'Visit'

    name = fields.Char(string="Sequence", default=lambda self: _('New'),
                       help='Sequence number for the visiting')

    visitor_id = fields.Many2one(
        'visitor.registration',
        string='Visitor Name',
        domain=[('state', '=', 'approved')],
        ondelete='set null',  # <--- This is the key change
        help='Select an approved visitor registration'
    )
    phone = fields.Char(string="Phone", required=True,
                        help='Phone number of the visitor')
    email = fields.Char(string="Email",
                        help='Email of the Visitor')

    reason_id = fields.Many2one(
        'fo.purpose',
        string='Purpose Of Visit',
        required=True,
        help='Select the purpose of the visit'
    )

    belonging_ids = fields.One2many('fo.belongings',
                                    'visit_id',
                                    string="Personal Belongings",
                                    help='Add the belongings details of'
                                         'employee here.')
    check_in_date = fields.Datetime(string="Check In Time", readonly=True,
                                    help='Visitor check in time automatically'
                                         'fills when he checked in to the'
                                         'office')
    check_out_date = fields.Datetime(string="Check Out Time", readonly=True,
                                     help='Visitor check out time automatically'
                                          'fills when he checked out from'
                                          'office')
    employee_id = fields.Many2one('hr.employee', string="Meeting With")
    department_id = fields.Many2one('hr.department', string="Department")
    state = fields.Selection([('draft', 'Draft'),
                              ('check_in', 'Checked In'),
                              ('check_out', 'Checked Out'),
                              ('cancel', 'Cancelled'),
                              ], tracking=True, default='draft',
                             help='Status of the visitor')
    visit_image = fields.Binary(string='Image', attachment=True,
                                help='Picture of the visit', required=True)

    vehicle_type = fields.Selection([
        ('bike', 'Bike'),
        ('bicycle', 'Bicycle'),
        ('car', 'Car'),
        ('scooter', 'Scooter'),
        ('motorcycle', 'Motorcycle'),
        ('truck', 'Truck'),
        ('van', 'Van'),
        ('bus', 'Bus'),
        ('taxi', 'Taxi'),
        ('other', 'Other'),
    ], string='Vehicle Type', tracking=True)

    vehicle_number = fields.Char(string='Vehicle Number', tracking=True, help='Enter vehicle number (e.g., ABC-1234)')

    guest_name = fields.Char(string='Guest Name', compute='_compute_guest_details', store=False)
    guest_mobile_number = fields.Char(string='Guest Mobile Number', compute='_compute_guest_details', store=False)

    visitor_type = fields.Selection([
        ("vip", "VIP"),
        ("candidate", "Candidate"),
        ("portal_guest", "Portal Guest"),
    ], string="Visitor Type", default="portal_guest", required=True, readonly=True, tracking=True)

    visit_date = fields.Date(
        string="Customer Visit Date",
        required=True,
        default=fields.Date.context_today,  # better than fields.Date.today
        readonly=True,
        store=True,  # must be stored for search/filter to work
        tracking=True,
    )

    visit_date_reg = fields.Date(
        string="Visit Date",
        default=fields.Date.context_today,
        required=True,
        tracking=True,
        readonly=True,
    )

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
    company_info = fields.Char(
        string="Company Name",
        help="Visiting person’s company details"
    )

    cancel_reason = fields.Char(string="Cancel Reason")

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

    guest_ids = fields.One2many(
        'fo.visitor.guest',
        'visit_id',
        string='Guests'
    )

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
        """Creating sequence"""
        for vals in vals_list:
            if not vals.get('name') or vals['name'] == _('New'):
                vals['name'] = self.env['ir.sequence'].next_by_code(
                    'fo.visit') or _('New')
        return super().create(vals_list)

    def action_cancel(self):
        """Action for cancelling the visitor"""
        for record in self:
            if not record.cancel_reason:
                raise ValidationError("Cancel Reason is required to cancel the visit.")
            record.state = "cancel"

    def action_check_in(self):
        """Action for checking in the visitor"""
        self.state = "check_in"
        self.check_in_date = datetime.datetime.now()

    def action_check_out(self):
        """Action for checking out the visitor"""
        self.state = "check_out"
        self.check_out_date = datetime.datetime.now()

    @api.onchange('visitor_id')
    def _onchange_visitor_id(self):
        if self.visitor_id:
            if self.visitor_id.phone:
                self.phone = self.visitor_id.phone
            if self.visitor_id.visit_image:
                self.visit_image = self.visitor_id.visit_image
            if self.visitor_id.email:
                self.email = self.visitor_id.email
            if self.visitor_id.visitor_type:
                self.visitor_type = self.visitor_id.visitor_type
            # Optionally update other fields like employee and department
            if self.visitor_id.employee_id:
                self.employee_id = self.visitor_id.employee_id
            if self.visitor_id.department_id:
                self.department_id = self.visitor_id.department_id
            # If your visitor has reasons, you can update reason_ids as well
            if self.visitor_id.reason_id:
                self.reason_id = [(6, 0, self.visitor_id.reason_id.id)]

    @api.onchange('employee_id')
    def _onchange_employee_id(self):
        if self.employee_id:
            self.department_id = self.employee_id.department_id


class VisitPurpose(models.Model):
    _name = 'fo.purpose'
    _description = 'Visit Purpose'

    name = fields.Char(string='Purpose', required=True,
                       help='Meeting purpose in short term.eg:Meeting.')
    description = fields.Text(string='Description Of Purpose',
                              help='Description for the Purpose.')


class FoVisitorGuest(models.Model):
    """Stores details about guests associated with the visit."""
    _name = 'fo.visitor.guest'
    _description = 'Visitor Guest Details'

    visit_id = fields.Many2one('fo.visit', string="Visit", ondelete='cascade')
    guest_name = fields.Char(string='Guest Name', required=True)
    guest_mobile_number = fields.Char(string='Guest Mobile Number')
    visitor_reg_id = fields.Many2one('visitor.registration', string="Visitor Registration")

    @api.depends('visit_id')
    def _compute_guest_details(self):
        """Compute guest details based on the related visit record."""
        for rec in self:
            visit = self.env['fo.visit'].search([('id', '=', rec.visit_id.id)], limit=1)
            if visit:
                rec.guest_name = visit.guest_name
                rec.guest_mobile_number = visit.guest_mobile_number
            else:
                rec.guest_name = False
                rec.guest_mobile_number = False
