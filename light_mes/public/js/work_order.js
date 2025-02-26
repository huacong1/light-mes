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
    }
}); 