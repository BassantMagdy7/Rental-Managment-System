# models/rental.py
from datetime import date

from odoo import models, fields, api

class ApartmentRental(models.Model):
    _name = 'apartment.rental'
    _description = 'Apartment Rental'

    apartment_id = fields.Many2one('apartment.apartment', required=True, string="Apartment")
    partner_id = fields.Many2one('res.partner', required=True, string="Customer")
    duration = fields.Integer(string="Duration", required=True)
    duration_unit = fields.Selection([
        ('day', 'Day'),
        ('month', 'Month'),
        ('year', 'Year')
    ], string="Duration Unit", required=True)
    payment_type = fields.Selection([
        ('full', 'Full Payment'),
        ('yearly', 'Yearly'),
        ('monthly', 'Monthly')
    ], string="Payment Type")
    invoice_ids = fields.Many2many('account.move', string="Invoices")
    # rent_date = fields.Datetime(string="Rent Date", default=fields.Datetime.now)
    start_date = fields.Date(string="Start Date", required=True)
    end_date = fields.Date(string="End Date", required=True)
    is_current = fields.Boolean(
        string="Currently Rented",
        compute="_compute_is_current",
        store=True
    )
    #Compute whether the current record is active today
    @api.depends('start_date', 'end_date')
    def _compute_is_current(self):
        today = date.today()
        for rec in self:
            if rec.start_date:
                rec.is_current = rec.start_date <= today <= (rec.end_date or today)
            else:
                rec.is_current = False