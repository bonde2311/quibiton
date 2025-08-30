# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import UserError


class VisitorRegistration(models.Model):
    _name = "visitor.registration"
    _description = "Visitor Registration"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "visit_date_reg desc, id desc"
    _rec_name = "visitor_name"

    name = fields.Char(string="Sequence", default=lambda self: _('New'),
                       help='Sequence number for the visiting')

    state = fields.Selection([
        ("draft", "Draft"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
        ("cancelled", "Cancelled")
        ,  # New state added
    ], string="Status", default="draft", tracking=True)

    is_assigned_to_me = fields.Boolean(
        string="Is Assigned To Me", compute="_compute_is_assigned_to_me", readonly=True, store=False
    )
    visitor_type = fields.Selection([
        ("vip", "VIP"),
        ("candidate", "Candidate"),
        ("portal_guest", "Portal Guest"),
    ], string="Visitor Type", default="portal_guest", required=True, readonly=True, tracking=True)

    visit_image = fields.Binary(
        string='Visitor Image',
        attachment=True,
        help='Picture of the visitor',

    )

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

    guest_ids = fields.One2many(
        'fo.visitor.guest',
        'visitor_reg_id',
        string='Guests'
    )

    reason_id = fields.Many2one(
        'fo.purpose',
        string='Purpose Of Visit',
        required=True,
        help='Select the purpose of the visit'
    )

    visit_date_reg = fields.Date(
        string="Visit Date",
        default=fields.Date.context_today,
        required=True,
        tracking=True,
        readonly=True,
    )

    visitor_name = fields.Char(string="Visitor Name", required=True, readonly=True, tracking=True)
    phone = fields.Char(string="Phone", required=True, readonly=True, tracking=True)
    email = fields.Char(string="Email", readonly=True)

    employee_id = fields.Many2one(
        "hr.employee", string="Meeting With", required=True, tracking=True, readonly=True
    )

    department_id = fields.Many2one('hr.department', string="Department", readonly=True)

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

    guest_name = fields.Char(string='Guest Name', compute='_compute_guest_details', store=False)
    guest_mobile_number = fields.Char(string='Guest Mobile Number', compute='_compute_guest_details', store=False)

    @api.model_create_multi
    def create(self, vals_list):
        """Assign sequence for Visitor Registration"""
        for vals in vals_list:
            if not vals.get('name') or vals['name'] == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code(
                    'visitor.registration'
                ) or 'New'
        return super().create(vals_list)

    def _compute_guest_details(self):
        for rec in self:
            visit = self.env['fo.visit'].search([('visitor_id', '=', rec.id)], limit=1)
            if visit:
                rec.guest_name = visit.guest_name
                rec.guest_mobile_number = visit.guest_mobile_number
            else:
                rec.guest_name = False
                rec.guest_mobile_number = False

    def _check_approval_rights(self):
        """Only the selected employee's user can approve/cancel."""
        for rec in self:
            if not rec.employee_id or not rec.employee_id.user_id:
                raise UserError(_("The selected employee has no linked user; cannot approve or reject."))
            if rec.employee_id.user_id.id != self.env.uid:
                raise UserError(_("Only the assigned employee can approve or reject this registration."))

    @api.depends("employee_id")
    def _compute_is_assigned_to_me(self):
        uid = self.env.uid
        for rec in self:
            rec.is_assigned_to_me = bool(rec.employee_id.user_id.id == uid)

    def action_approve(self):
        self._check_approval_rights()
        for rec in self:
            if rec.state != "draft":
                raise UserError(_("Only draft registrations can be approved."))

            # Step 1: Update state
            rec.state = "approved"

            # Step 2: Create or update `fo.visit` record
            existing_visit = self.env['fo.visit'].search([('visitor_id', '=', rec.id)], limit=1)

            visit_vals = {
                'visitor_id': rec.id,
                'phone': rec.phone,
                'email': rec.email,
                'visitor_type': rec.visitor_type,
                'visit_date_reg': rec.visit_date_reg,
                'reason_id': rec.reason_id.id,
                'employee_id': rec.employee_id.id,
                'department_id': rec.department_id.id,
                'visit_image': rec.visit_image,
                'street': rec.street,
                'street2': rec.street2,
                'zip': rec.zip,
                'city': rec.city,
                'state_id': rec.state_id.id if rec.state_id else False,
                'country_id': rec.country_id.id if rec.country_id else False,
                'company_info': rec.company_info or False,
                'vehicle_type': rec.vehicle_type,
                'vehicle_number': rec.vehicle_number,
            }

            if existing_visit:
                existing_visit.write(visit_vals)
                visit_record = existing_visit
            else:
                visit_record = self.env['fo.visit'].create(visit_vals)

            # Step 3: Clear existing guest records before copying
            visit_record.guest_ids.unlink()

            # Then copy guest records from registration
            for guest in rec.guest_ids:
                self.env['fo.visitor.guest'].create({
                    'visit_id': visit_record.id,
                    'guest_name': guest.guest_name,
                    'guest_mobile_number': guest.guest_mobile_number,
                })

            # Step 4: Create corresponding `fo.visitor` entry
            visitor_vals = {
                'visitor_id': rec.id,
                'phone': rec.phone,
                'email': rec.email,
                'visitor_type': rec.visitor_type,
                'visit_date_reg': rec.visit_date_reg,
                'reason_id': rec.reason_id.id,
                'employee_id': rec.employee_id.id,
                'department_id': rec.department_id.id,
                'visit_image': rec.visit_image,
                'street': rec.street,
                'street2': rec.street2,
                'zip': rec.zip,
                'city': rec.city,
                'state_id': rec.state_id.id if rec.state_id else False,
                'country_id': rec.country_id.id if rec.country_id else False,
                'company_info': rec.company_info or False,
            }

            self.env['fo.visitor'].create(visitor_vals)

    def action_reject(self):
        """Reject the visitor registration. Only assigned employee can do it."""
        self._check_approval_rights()
        for rec in self:
            if rec.state != "draft":
                raise UserError(_("Only draft registrations can be rejected."))
            rec.state = "rejected"

    def action_cancel(self):
        self._check_approval_rights()
        for rec in self:
            if rec.state == "cancelled":
                continue
            rec.state = "cancelled"
