frappe.ui.form.on('Work Order', {
    production_item: function(frm) {
        if(!frm.doc.production_item || !frm.doc.company) return;
        
        // 使用setTimeout延迟执行，让标准代码先完成所有操作
        setTimeout(function() {
            if(frm.doc.production_item) {
                // 查询匹配的物料默认值
                frappe.call({
                    method: "frappe.client.get_list",
                    args: {
                        doctype: "Item Default",
                        filters: {
                            "parent": frm.doc.production_item,
                            "company": frm.doc.company
                        },
                        parent: "Item",
                        fields: ["custom_default_plant_floor"]
                    },
                    callback: function(r) {
                        if(r.message && r.message.length > 0 && r.message[0].custom_default_plant_floor) {
                            frm.set_value('custom_plant_floor', r.message[0].custom_default_plant_floor);
                        }
                    }
                });
            }
        }, 500); // 延迟500毫秒
    },
    
    company: function(frm) {
        frm.trigger('production_item');
    },
    
    // 添加车间字段变化的处理器
    custom_plant_floor: function(frm) {
        if(!frm.doc.custom_plant_floor) return;
        
        // 查询车间文档以获取仓库信息
        frappe.call({
            method: "frappe.client.get",
            args: {
                doctype: "Plant Floor",
                name: frm.doc.custom_plant_floor
            },
            callback: function(r) {
                if(r.message) {
                    let plant_floor = r.message;
                    
                    // 如果车间有定义相关仓库，则更新工单的仓库字段
                    let fields_to_update = {};
                    
                    // 使用正确的字段名进行条件检查和赋值
                    if(plant_floor.warehouse) 
                        fields_to_update.wip_warehouse = plant_floor.warehouse;

                    if(plant_floor.custom_default_source_warehouse) 
                        fields_to_update.source_warehouse = plant_floor.custom_default_source_warehouse;
                    
                    if(plant_floor.custom_default_finished_goods_warehouse) 
                        fields_to_update.fg_warehouse = plant_floor.custom_default_finished_goods_warehouse;
                    
                    if(plant_floor.custom_default_scrap_warehouse) 
                        fields_to_update.scrap_warehouse = plant_floor.custom_default_scrap_warehouse;
                    
                    // 如果有字段需要更新，一次性设置多个值
                    if(Object.keys(fields_to_update).length > 0) {
                        frm.set_value(fields_to_update);
                    }
                }
            }
        });
    },
    
    // 当工单数量变化时，更新所有工序的委外单价
    qty: function(frm) {
        if (frm.doc.operations && frm.doc.operations.length > 0) {
            frm.doc.operations.forEach(function(row) {
                if (row.operation && row.custom_supplier) {
                    update_subcontracting_price(frm, row);
                }
            });
        }
    },
    
    // 当BOM变化时，可能需要重新计算委外单价
    bom_no: function(frm) {
        // BOM变化后，系统会自动重新加载工序，所以不需要在这里处理
    }
});

// 扩展Work Order Operation子表功能
frappe.ui.form.on('Work Order Operation', {
    // 当工序变化时
    operation: function(frm, cdt, cdn) {
        let row = locals[cdt][cdn];
        update_subcontracting_price(frm, row);
    },
    
    // 当供应商变化时
    custom_supplier: function(frm, cdt, cdn) {
        let row = locals[cdt][cdn];
        update_subcontracting_price(frm, row);
    },
    
    // 添加新的处理函数：当含税单价变化时
    custom_service_price_with_tax: function(frm, cdt, cdn) {
        let row = locals[cdt][cdn];
        if (row.custom_service_price_with_tax && row.custom_tax_rate) {
            // 计算不含税单价 = 含税单价 / (1 + 税率/100)
            let tax_rate = row.custom_tax_rate / 100;
            let price_without_tax = flt(row.custom_service_price_with_tax / (1 + tax_rate));
            
            // 检查新值是否与当前值相同（避免循环触发）
            if (Math.abs(flt(row.custom_service_price - price_without_tax)) > 0.001) {
                // 设置标志，表示这是由含税单价触发的更新
                row._updating_from_tax_price = true;
                
                // 更新不含税单价字段
                frappe.model.set_value(cdt, cdn, 'custom_service_price', price_without_tax);
                
                // 清除标志
                setTimeout(() => {
                    row._updating_from_tax_price = false;
                }, 0);
            }
        }
    },
    
    // 当税率变化时
    custom_tax_rate: function(frm, cdt, cdn) {
        let row = locals[cdt][cdn];
        if (row.custom_service_price_with_tax && row.custom_tax_rate) {
            // 计算不含税单价 = 含税单价 / (1 + 税率/100)
            let tax_rate = row.custom_tax_rate / 100;
            let price_without_tax = flt(row.custom_service_price_with_tax / (1 + tax_rate));
            
            // 检查新值是否与当前值相同（避免循环触发）
            if (Math.abs(flt(row.custom_service_price - price_without_tax)) > 0.001) {
                // 更新不含税单价字段
                frappe.model.set_value(cdt, cdn, 'custom_service_price', price_without_tax);
            }
        } else if (row.custom_service_price && row.custom_tax_rate) {
            // 如果没有含税单价但有不含税单价和税率，计算含税单价
            let tax_rate = row.custom_tax_rate / 100;
            let price_with_tax = flt(row.custom_service_price * (1 + tax_rate));
            
            // 检查新值是否与当前值相同（避免循环触发）
            if (Math.abs(flt(row.custom_service_price_with_tax - price_with_tax)) > 0.001) {
                // 更新含税单价字段
                frappe.model.set_value(cdt, cdn, 'custom_service_price_with_tax', price_with_tax);
            }
        }
    },
    
    // 当不含税单价变化时，更新含税单价
    custom_service_price: function(frm, cdt, cdn) {
        let row = locals[cdt][cdn];
        
        // 如果这是由含税单价触发的更新，不要再触发回去
        if (row._updating_from_tax_price) {
            return;
        }
        
        if (row.custom_service_price && row.custom_tax_rate) {
            // 计算含税单价 = 不含税单价 * (1 + 税率/100)
            let tax_rate = row.custom_tax_rate / 100;
            let price_with_tax = flt(row.custom_service_price * (1 + tax_rate));
            
            // 检查新值是否与当前值相同（避免循环触发）
            if (Math.abs(flt(row.custom_service_price_with_tax - price_with_tax)) > 0.001) {
                // 更新含税单价字段
                frappe.model.set_value(cdt, cdn, 'custom_service_price_with_tax', price_with_tax);
            }
        }
    }
});

// 更新委外单价的函数
function update_subcontracting_price(frm, row) {
    // 检查必要字段是否已填写
    if (!frm.doc.company || !frm.doc.production_item || !row.operation || !row.custom_supplier || !frm.doc.qty) {
        return;
    }
    
    // 调用后端方法获取委外单价
    frappe.call({
        method: "light_mes.light_mes.doctype.subcontracting_service_price.subcontracting_service_price.get_subcontracting_price",
        args: {
            company: frm.doc.company,
            supplier: row.custom_supplier,
            qty: frm.doc.qty, // 使用工单的数量
            item_code: frm.doc.production_item, // 使用工单的物料
            operation: row.operation,
            // 使用当前日期
            price_date: frappe.datetime.get_today()
        },
        callback: function(r) {
            if (r.message !== undefined) {
                // 更新单价字段
                frappe.model.set_value(row.doctype, row.name, 'custom_service_price', r.message);
                
                // 如果价格为0，显示提示
                if (r.message === 0) {
                    frappe.show_alert({
                        message: __('No subcontracting price found for the selected item, operation and supplier.'),
                        indicator: 'orange'
                    });
                }
                
                // 如果有税率，同时更新含税单价
                if (row.custom_tax_rate) {
                    let tax_rate = row.custom_tax_rate / 100;
                    let price_with_tax = flt(r.message * (1 + tax_rate));
                    frappe.model.set_value(row.doctype, row.name, 'custom_service_price_with_tax', price_with_tax);
                }
            }
        }
    });
} 