/** @odoo-module **/

import { PaymentScreen } from "@point_of_sale/app/screens/payment_screen/payment_screen";
import { patch } from "@web/core/utils/patch";
import { AlertDialog } from "@web/core/confirmation_dialog/confirmation_dialog";
import { _t } from "@web/core/l10n/translation";

/**
 * Tarea 3: Agregar botón "Boleta" en el PaymentScreen.
 *
 * Al hacer clic en el botón Boleta, se muestra una ventana (AlertDialog)
 * indicando el monto total a pagar del pedido actual.
 *
 * La plantilla XML correspondiente está en:
 * static/src/xml/payment_screen_patch.xml
 */
patch(PaymentScreen.prototype, {
    clickBoleta() {
        const order = this.pos.get_order();
        const total = order.get_total_with_tax();
        const formattedTotal = this.env.utils.formatCurrency(total);

        this.dialog.add(AlertDialog, {
            title: _t("Boleta de Venta"),
            body: _t("Monto total a pagar: %s", formattedTotal),
        });
    },
});
