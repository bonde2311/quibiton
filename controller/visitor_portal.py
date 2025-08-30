# -*- coding: utf-8 -*-
from odoo import http, fields, _
from odoo.http import request
import base64


class VisitorWebsiteController(http.Controller):

    @http.route(['/visitor-registration'], type='http', auth='public', website=True, sitemap=True)
    def visitor_registration_form(self, **kwargs):
        employees = request.env['hr.employee'].sudo().search([('active', '=', True)], order="name asc")
        departments = request.env['hr.department'].sudo().search([])
        purposes = request.env['fo.purpose'].sudo().search([])
        states = request.env['res.country.state'].sudo().search([])
        countries = request.env['res.country'].sudo().search([])
        default_visit_date = fields.Date.today()

        # Define vehicle types (match your model's selection)
        vehicle_types = [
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
        ]

        return request.render('front_office_management.template_visitor_registration', {
            'employees': employees,
            'departments': departments,
            'purposes': purposes,
            'states': states,
            'countries': countries,
            'default_visit_date': default_visit_date,
            'vehicle_types': vehicle_types,
            'prefill': {},

        })

    @http.route(['/visitor-registration/submit'], type='http', auth='public', methods=['POST'], website=True, csrf=True)
    def visitor_registration_submit(self, **post):

        vals = {
            'visitor_type': post.get('visitor_type') or 'portal_guest',
            'visit_date_reg': post.get('visit_date_reg') or fields.Date.today(),
            'visitor_name': post.get('visitor_name'),
            'phone': post.get('phone'),
            'email': post.get('email') or False,
            'employee_id': int(post.get('employee_id')) if post.get('employee_id') else False,
            'department_id': int(post.get('department_id')) if post.get('department_id') else False,
            'reason_id': int(post.get('reason_id')) if post.get('reason_id') else False,
            'street': post.get('street') or False,
            'street2': post.get('street2') or False,
            'zip': post.get('zip') or False,
            'city': post.get('city') or False,
            'state_id': int(post.get('state_id')) if post.get('state_id') else False,
            'country_id': int(post.get('country_id')) if post.get('country_id') else False,
            'company_info': post.get('company_info') or False,
            'vehicle_type': post.get('vehicle_type') or False,
            'vehicle_number': post.get('vehicle_number') or False,
            # 'guest_name': post.get('guest_name') or False,
            # 'guest_mobile_number': post.get('guest_mobile_number') or False,

        }

        upload = request.httprequest.files.get('visit_image')
        if upload:
            vals['visit_image'] = base64.b64encode(upload.read())

        # Validation block
        missing = []
        for k, label in [('visitor_name', _("Visitor Name")), ('phone', _("Phone")),
                         ('employee_id', _("Meeting With"))]:
            if not vals.get(k):
                missing.append(label)

            # For example, if vehicle_type is selected, vehicle_number might be mandatory
            if vals.get('vehicle_type') and not vals.get('vehicle_number'):
                missing.append(_("Vehicle Number"))

        if missing:
            return request.render('front_office_management.template_visitor_registration', {
                'error': _("Please fill: %s") % ", ".join(missing),
                'employees': request.env['hr.employee'].sudo().search([('active', '=', True)], order="name asc"),
                'departments': request.env['hr.department'].sudo().search([]),
                'purposes': request.env['fo.purpose'].sudo().search([]),
                'default_visit_date': fields.Date.today(),
                'vehicle_types': [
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
                ],
                'prefill': post,

            })

        # Create visitor record
        registration = request.env['visitor.registration'].sudo().create(vals)

        # Get guest lists from form (use httprequest.form, not post dict)
        guest_names = request.httprequest.form.getlist('guest_name[]')
        guest_mobiles = request.httprequest.form.getlist('guest_mobile_number[]')

        for name, mobile in zip(guest_names, guest_mobiles):
            if name or mobile:
                request.env['fo.visitor.guest'].sudo().create({
                    'visitor_reg_id': registration.id,
                    'guest_name': name,
                    'guest_mobile_number': mobile,
                })

        return request.render('front_office_management.template_visitor_registration_thank', {})
