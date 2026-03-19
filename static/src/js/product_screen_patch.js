/** @odoo-module **/

import { ProductScreen } from "@point_of_sale/app/screens/product_screen/product_screen";
import { patch } from "@web/core/utils/patch";
import { AlertDialog } from "@web/core/confirmation_dialog/confirmation_dialog";
import { _t } from "@web/core/l10n/translation";

/**
 * Tarea 2: Mostrar alerta y BLOQUEAR cuando se selecciona un producto con precio S/ 0.0
 *
 * Se parchea el método addProductToOrder de ProductScreen.
 * Cuando el precio del producto es 0, se muestra una advertencia mediante
 * AlertDialog y se bloquea la adición del producto al pedido.
 */
patch(ProductScreen.prototype, {
    async addProductToOrder(product) {
        if (product.lst_price === 0) {
            this.dialog.add(AlertDialog, {
                title: _t("Advertencia - Precio S/ 0.00"),
                body: _t(
                    'El producto "%s" tiene un precio de S/ 0.00. ' +
                    "Verifique el precio antes de continuar.",
                    product.display_name
                ),
            });
            return;
        }
        return super.addProductToOrder(...arguments);
    },
});
