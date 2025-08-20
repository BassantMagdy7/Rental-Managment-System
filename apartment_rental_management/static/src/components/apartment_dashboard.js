/** @odoo-module **/

import { Component, useState, onWillStart } from '@odoo/owl';
import { registry } from '@web/core/registry';
import { useService } from '@web/core/utils/hooks';

export class ApartmentDashboard extends Component {
    setup() {
        this.orm = useService('orm');
        this.state = useState({
            totalApartments: 0,
            rentedApartments: 0,
            totalPaid: 0,
            currencyCode: 'USD', // default in case of error
        });

        onWillStart(async () => {
            try {
                // Fetch apartment and invoice data in parallel
                const [apartmentData, invoiceData, companyData] = await Promise.all([
                    this.orm.searchRead('apartment.apartment', [], ['is_rented']),
                    this.orm.searchRead(
                        'account.move',
                        [['move_type', '=', 'out_invoice'], ['payment_state', '=', 'paid']],
                        ['amount_total']
                    ),
                    this.orm.searchRead('res.company', [], ['currency_id'], { limit: 1 }),
                ]);

                // Fetch currency code from res.currency
                if (companyData.length && companyData[0].currency_id) {
                    const currencyId = companyData[0].currency_id[0];
                    const [currencyData] = await this.orm.searchRead(
                        'res.currency',
                        [['id', '=', currencyId]],
                        ['name']
                    );
                    if (currencyData && currencyData.name) {
                        this.state.currencyCode = currencyData.name;
                    }
                }

                // update apartment & invoice
                this.state.totalApartments = apartmentData.length;
                this.state.rentedApartments = apartmentData.filter(a => a.is_rented).length;
                this.state.totalPaid = invoiceData.reduce((sum, inv) => sum + inv.amount_total, 0);
            } catch (error) {
                console.error('Error loading dashboard data:', error);
                this.state.totalApartments = 0;
                this.state.rentedApartments = 0;
                this.state.totalPaid = 0;
                this.state.currencyCode = 'USD';
            }
        });
    }

    formatCurrency(value) {
        return new Intl.NumberFormat('en-US', {
            style: 'currency',
            currency: this.state.currencyCode,
        }).format(value);
    }
}
ApartmentDashboard.template = "apartment_rental_management.ApartmentDashboard";

registry.category("actions").add("apartment_dashboard_action", ApartmentDashboard);
