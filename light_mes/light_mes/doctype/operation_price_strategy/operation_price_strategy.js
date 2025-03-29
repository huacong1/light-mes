// Copyright (c) 2025, qiushike and contributors
// For license information, please see license.txt

// frappe.ui.form.on("Operation Price Strategy", {
// 	refresh(frm) {

// 	},
// });

frappe.ui.form.on('Operation Price Strategy', {
    refresh: function(frm) {
        frm.set_query("price_doctype", function() {
            return {
                query: "light_mes.light_mes.doctype.operation_price_strategy.operation_price_strategy.get_valid_price_doctypes"
            };
        });
    },
});
