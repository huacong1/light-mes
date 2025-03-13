// Copyright (c) 2025, qiushike and contributors
// For license information, please see license.txt

frappe.ui.form.on("Job Card Scan Input", {
	setup(frm){
		frm.set_query("work_order", function () {
			return {
				filters: [
					["Work Order", "docstatus", "=", 1],
					["Work Order", "status", "in", ["Not Started", "In Process"]]
				],
			};
		});
		//设置为该工单下个工序
		// frm.set_query("operation", function () {
		// 	return {
			
		// 	};
		// });
		frm.set_query("defect_code", "tracking_details", function (doc, cdt, cdn) {			
			return {
				query: "light_mes.light_mes.doctype.job_card_scan_input.job_card_scan_input.defect_code_query",
				filters: {
					operation: frm.doc.operation,
				},
			};		
		})
		frm.set_query("employee", function () {			
			return {
				query: "light_mes.light_mes.doctype.job_card_scan_input.job_card_scan_input.employee_query",
				filters: {
					operation: frm.doc.operation,
				},
			};		
		})
		frm.set_query("tracking_number", "tracking_details", function (doc, cdt, cdn) {			
			return {
				filters: {
					work_order: frm.doc.work_order,
				},
			};		
		})
	},
	work_order(frm){
		frm.call({
			method: "get_work_order_next_operations",
			doc: frm.doc,
			callback: function (r) {
				const operations = r.message;
				if (operations) {
					["operation", "dynamic_fields", "job_card", "for_quantity"].forEach(field => refresh_field(field));										
					if (operations.length === 1) {
						frm.set_df_property("operation", "read_only", 1);
					} else {
						// 设置下拉框可开始的下道（并行）工序
						frm.set_query("operation", function () {
							return {
								filters: {
									name: ["in", operations],
								},
							};
						});
					}
				}
			},
		});
	},
    refresh: function (frm) {
		frm.disable_save();
		frm.page.set_primary_action(__("Update Job Card"), () => {
			let btn_primary = frm.page.btn_primary.get(0);
			let freeze_message;
			freeze_message = __("Updating Job Card ...");
			
			return frm.call({
				doc: frm.doc,
				btn: $(btn_primary),
				method: "update_job_card",
				freeze: 1,
				freeze_message: freeze_message,
				callback: function (r) {
					frm.reload_doc();
					frappe.show_alert(__("Updated Job Card OK"));
				}	
			});
		});
    },
	fetch_tracking_numbers(frm) {
        if (frm.doc.work_order && frm.doc.operation){
            show_fetch_tracking_numbers_dialog(frm);
        }
	},

    tracking_number: function (frm) {
		if (frm.doc.tracking_number && frm.doc.tracking_number.length>10){
			let details = frm.doc.tracking_details;
			let tracking_field = frm.get_field("tracking_number");
			if (details.length && details.filter(r => r.tracking_number===frm.doc.tracking_number).length>0){
				tracking_field.set_description(__("Duplicate Scan"));
				frm.set_value("tracking_number", "");
			} else {
				frm.call({
					method: "get_tracking_number",
					doc: frm.doc,
					callback: function (r) {
						refresh_field("tracking_details");
						frm.set_value("tracking_number", "");
						if (!r.message){
							tracking_field.set_description(__("Scanned OK"));
						}
					},
				});
			}						
		}
	},
});

// 自定义对话框函数
function show_fetch_tracking_numbers_dialog(frm) {	
	// 创建对话框
	const d = new frappe.ui.Dialog({
		title: __("Select Tracking Numbers"),
		fields: [
			{
				fieldtype: 'HTML',
				fieldname: 'results_area'
			}
		],
		primary_action_label: __('Add Tracking Numbers'),
		primary_action: function() {
			// 获取选中的项目
			const selected_items = [];
			d.$wrapper.find('input[type=checkbox]:checked').each(function() {
				if ($(this).attr('id') !== 'select-all') {
					const item = JSON.parse($(this).attr('data-item'));
					selected_items.push(item);
				}
			});
			
			if (selected_items.length === 0) {
				frappe.msgprint(__('Please select at least one item'));
				return;
			}
			
			// 添加项目到表单 - 传递对话框对象
			add_items_to_form(frm, selected_items, d);
			
			// 关闭对话框
			d.hide();
		}
	});
	
	// 设置对话框宽度
	//d.$wrapper.find('.modal-dialog').css('max-width', '90%');
	//d.$wrapper.find('.modal-dialog').css('width', '500px');
	
	// 显示对话框
	d.show();
	
	// 初始搜索
	search_items();
	
	// 添加延迟搜索功能
	let search_timeout = null;
	d.$wrapper.find('input[data-fieldname="search"]').on('input', function() {
		clearTimeout(search_timeout);
		search_timeout = setTimeout(function() {
			search_items();
		}, 300);
	});
	
	// 搜索函数
	function search_items() {		
		// 执行查询
		frappe.call({
			method: 'light_mes.light_mes.doctype.job_card_scan_input.job_card_scan_input.get_tracking_numbers',
			args: {
				work_order: frm.doc.work_order,
				operation: frm.doc.operation,				
			},
			callback: function(r) {
				if (r.message && r.message.length > 0) {
					// 构建表格HTML 宽度要减少
					let html = `
					<div style="max-height: 200px; overflow-y: auto; margin-top: 15px;">
						<table class="table table-bordered table-hover" style="cursor: pointer; width: 100%;">
							<thead>
								<tr class="active">
									<th style="width: 5px; text-align: center;">
										<input type="checkbox" id="select-all">
									</th>
									<th style="width: 80%; text-align: left; vertical-align: middle;">${__('Tracking Number')}</th>									
								</tr>
							</thead>
							<tbody>
					`;
					
					let filtered_items = r.message;				
					filtered_items.forEach(function(item) {
						const item_json = JSON.stringify(item);
						html += `
							<tr>
								<td style="text-align: center;"><input type="checkbox" data-item='${item_json}'></td>
								<td style="overflow: hidden; text-overflow: ellipsis; white-space: nowrap; text-align: left;">${item.tracking_number || ''}</td>								
							</tr>
						`;
					});
					
					html += `
							</tbody>
						</table>
					</div>
					`;
					
					d.fields_dict.results_area.$wrapper.html(html);
					
					// 添加全选功能
					d.$wrapper.find('#select-all').on('click', function() {
						const checked = $(this).prop('checked');
						d.$wrapper.find('input[type=checkbox]').prop('checked', checked);
					});
					
					// 添加行点击选择功能
					d.$wrapper.find('tbody tr').on('click', function(e) {
						if (e.target.type !== 'checkbox') {
							const checkbox = $(this).find('input[type=checkbox]');
							checkbox.prop('checked', !checkbox.prop('checked'));
						}
					});
					
					// 添加鼠标悬停显示完整内容的功能
					d.$wrapper.find('td[style*="overflow: hidden"]').each(function() {
						$(this).attr('title', $(this).text());
					});
				} else {
					d.fields_dict.results_area.$wrapper.html(`
						<div class="text-center" style="margin-top: 20px;">
							<p>${__('No items found')}</p>
						</div>
					`);
                    d.hide();
				}
			}
		});
	}
}

// 添加到表单子表
function add_items_to_form(frm, selected_items, dialog) {
	// 清空现有行
    const child_field = 'tracking_details';
	frm.clear_table(child_field);
	
	// 添加选中行
	selected_items.forEach(function(item) {
		const child = frm.add_child(child_field);		
		// 设置基本字段
		child.tracking_number = item.tracking_number;		
	});
	
	// 刷新表格
	frm.refresh_field(child_field);
}