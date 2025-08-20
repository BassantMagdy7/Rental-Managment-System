from datetime import timedelta

from odoo import models, fields, api
from odoo.exceptions import UserError
from dateutil.relativedelta import relativedelta


class ApartmentInvoiceWizard(models.TransientModel):
    _name = 'apartment.invoice.wizard'
    _description = 'Apartment Invoice Wizard'

    apartment_id = fields.Many2one('apartment.apartment', required=True)
    partner_id = fields.Many2one('res.partner', string='Customer', required=True)
    duration = fields.Integer(string="Duration", required=True, default=1)
    duration_unit = fields.Selection([
        ('day', 'Day'),
        ('month', 'Month'),
        ('year', 'Year')
    ], string="Rent Duration", default='month')
    payment_type = fields.Selection([
        ('full', 'Full Payment'),
        ('yearly', 'Yearly'),
        ('monthly', 'Monthly')
    ], string="Payment Type", default='full')
    start_date = fields.Date(string="Start Date", required=True, default=fields.Date.today)
    end_date = fields.Date(string="End Date", compute='_compute_end_date', store=True)

    @api.depends('duration', 'duration_unit', 'start_date')
    def _compute_end_date(self):
        for record in self:
            if record.start_date and record.duration and record.duration_unit:
                if record.duration_unit == 'day':
                    record.end_date = record.start_date + timedelta(days=record.duration)
                elif record.duration_unit == 'month':
                    record.end_date = record.start_date + relativedelta(months=record.duration)
                elif record.duration_unit == 'year':
                    record.end_date = record.start_date + relativedelta(years=record.duration)
            else:
                record.end_date = False

    @api.onchange('duration_unit')
    def _onchange_duration_unit(self):
        if self.duration_unit != 'year':
            self.payment_type = False

    def action_confirm_invoice(self):
        self.ensure_one()
        apartment = self.apartment_id

        if self.duration <= 0:
            raise UserError("Duration must be greater than 0.")

        if not self.end_date:
            self._compute_end_date()

        invoices = []

        if self.duration_unit != 'year':
            price = apartment.rent_amount * self.duration
            invoice = self.env['account.move'].create({
                'move_type': 'out_invoice',
                'partner_id': self.partner_id.id,
                'invoice_line_ids': [(0, 0, {
                    'name': f'Rent for {apartment.name} - {self.duration} {self.duration_unit}(s)',
                    'quantity': 1,
                    'price_unit': price,
                })]
            })

            # Create apartment rental record
            rental = self.env['apartment.rental'].create({
                'apartment_id': apartment.id,
                'partner_id': self.partner_id.id,
                'duration': self.duration,
                'duration_unit': self.duration_unit,
                'start_date': self.start_date,
                'end_date': self.end_date,
                'payment_type': self.payment_type,
                'invoice_ids': [(6, 0, [invoice.id])],
            })

            apartment._compute_rented_status()

            return {
                'type': 'ir.actions.act_window',
                'name': 'Created Invoice',
                'res_model': 'account.move',
                'res_id': invoice.id,
                'view_mode': 'form',
                'target': 'current',
            }
        # If duration_unit is 'year', handle based on payment_type
        if self.payment_type == 'full':
            yearly_rent = apartment.rent_amount * 12  # Convert monthly to yearly
            total_price = yearly_rent * self.duration
            invoices.append((f'Full rent for {self.duration} year(s)', total_price))

        elif self.payment_type == 'yearly':
            # For yearly payments: monthly rent * 12 for each year
            yearly_rent = apartment.rent_amount * 12
            for i in range(self.duration):
                invoices.append((f'Rent for Year {i + 1}', yearly_rent))

        elif self.payment_type == 'monthly':
            # For monthly payments: keep the monthly rent as is
            monthly_price = apartment.rent_amount
            total_months = self.duration * 12
            for i in range(total_months):
                invoices.append((f'Rent for Month {i + 1}', monthly_price))

        else:
            raise UserError("Invalid payment type.")

        created_invoices = []
        for name, amount in invoices:
            invoice = self.env['account.move'].create({
                'move_type': 'out_invoice',
                'partner_id': self.partner_id.id,
                'invoice_line_ids': [(0, 0, {
                    'name': f'{name} - {apartment.name}',
                    'quantity': 1,
                    'price_unit': amount,
                })]
            })
            created_invoices.append(invoice.id)

        # Create the rental record with all invoices
        self.env['apartment.rental'].create({
            'apartment_id': apartment.id,
            'partner_id': self.partner_id.id,
            'duration': self.duration,
            'start_date': self.start_date,
            'end_date': self.end_date,
            'duration_unit': self.duration_unit,
            'payment_type': self.payment_type,
            'invoice_ids': [(6, 0, created_invoices)],
        })

        # Update apartment status
        apartment._compute_rented_status()

        return {
            'type': 'ir.actions.act_window',
            'name': 'Created Invoices',
            'res_model': 'account.move',
            'view_mode': 'tree,form',
            'domain': [('id', 'in', created_invoices)],
            'target': 'current',
        }