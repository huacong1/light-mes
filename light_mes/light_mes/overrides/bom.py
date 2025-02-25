import frappe
from frappe import _
from frappe.utils import flt
from erpnext.manufacturing.doctype.bom.bom import BOM

class CustomBOM(BOM):
    @frappe.whitelist()
    def get_routing(self):
        """重写获取工艺路线方法，增加自定义字段"""
        if self.routing:
            self.set("operations", [])
            fields = [
                "sequence_id",
                "operation",
                "workstation",
                "workstation_type", 
                "description",
                "time_in_mins",
                "batch_size",
                "operating_cost",
                "idx",
                "hour_rate",
                "set_cost_based_on_bom_qty",
                "fixed_time",
                # 添加自定义字段
                "custom_is_subcontracting",
                "custom_enable_wip_receipt",
                "custom_supplier",
                "custom_service_price"
            ]

            for row in frappe.get_all(
                "BOM Operation",
                fields=fields,
                filters={"parenttype": "Routing", "parent": self.routing},
                order_by="sequence_id, idx",
            ):
                child = self.append("operations", row)
                child.hour_rate = flt(row.hour_rate / self.conversion_rate, child.precision("hour_rate")) 