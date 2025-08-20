from datetime import date, timedelta
from dateutil.relativedelta import relativedelta
from odoo import models, fields, api

class Apartment(models.Model):
    _name = 'apartment.apartment'
    _description = 'Apartment'

    name = fields.Char(required=True)
    #related field to apartment_type
    type_id = fields.Many2one('apartment.type', string='Type')
    number = fields.Char(string='Apartment Number', required=True, copy=False, readonly=True, default='New')
    rent_amount = fields.Float(string='Rent Amount')
    rent_per = fields.Selection([
        ('day', 'Day'),
        ('month', 'Month'),
        ('year', 'Year'),
    ], string='Rent Per', default='month')
    #related field to apartment_rental
    rental_ids = fields.One2many('apartment.rental', 'apartment_id', string="Rentals")
    is_rented = fields.Boolean(
        string="Is Rented Now",
        compute="_compute_rented_status",
        store=True
    )
    current_rental_start = fields.Date(string="Rental Start", compute="_compute_rented_status", store=True)
    current_rental_end = fields.Date(string="Rental End", compute="_compute_rented_status", store=True)

    @api.depends('rental_ids', 'rental_ids.start_date', 'rental_ids.end_date')
    def _compute_rented_status(self):
        today = fields.Date.today()
        for apartment in self:
            current_rental = apartment.rental_ids.filtered(
                lambda r: r.start_date and r.start_date <= today and (not r.end_date or r.end_date >= today))
            if current_rental:
                latest_rental = current_rental.sorted('start_date', reverse=True)[0]
                apartment.is_rented = True
                apartment.current_rental_start = latest_rental.start_date
                apartment.current_rental_end = latest_rental.end_date
            else:
                apartment.is_rented = False
                apartment.current_rental_start = False
                apartment.current_rental_end = False

    #auto generated sequence
    @api.model
    def create(self, vals):
        if vals.get('number', 'New') == 'New':
            vals['number'] = self.env['ir.sequence'].next_by_code('apartment.sequence') or 'New'
        return super().create(vals)
    #Opens a popup wizard to create an invoice
    def action_create_invoice_popup(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Create Invoice',
            'res_model': 'apartment.invoice.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_apartment_id': self.id,
            }
        }