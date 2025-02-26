// Copyright (c) 2025, qiushike and contributors
// For license information, please see license.txt

frappe.ui.form.on("Wip Transfer", {
	refresh(frm) {
		// 设置供应商字段的过滤条件
		frm.set_query("from_supplier", function() {
			return {
				query: "light_mes.light_mes.doctype.wip_transfer.wip_transfer.get_subcontracting_suppliers",
				filters: {
					"company": frm.doc.company
				}
			};
		});

		frm.set_query("to_supplier", function() {
			return {
				query: "light_mes.light_mes.doctype.wip_transfer.wip_transfer.get_subcontracting_suppliers",
				filters: {
					"company": frm.doc.company
				}
			};
		});

		// 设置明细表中加工单的过滤条件
		frm.set_query("job_card", "wip_transfer_item", function(doc, cdt, cdn) {
			let row = locals[cdt][cdn];
			let filters = {
				'docstatus': 0,  // 草稿状态
				'company': doc.company,
			};
			
			// 如果选择了工单，则限制工单
			if (row.work_order) {
				filters['work_order'] = row.work_order;
			}
			
			// 如果是委外发料或入库，则限制供应商
			if (doc.type === 'Send to Supplier' || doc.type === 'Receive from Supplier') {
				filters['custom_supplier'] = doc.from_supplier;
			}
			
			// 添加车间过滤条件
			filters['custom_plant_floor'] = doc.plant_floor;
			
			return {
				filters: filters
			};
		});
	}
});

frappe.ui.form.on('Wip Transfer Item', {
	// 当工单变化时，清空加工单
	work_order: function(frm, cdt, cdn) {
		let row = locals[cdt][cdn];
		if (row.work_order) {
			frappe.model.set_value(cdt, cdn, 'job_card', '');
		}
	}
});

