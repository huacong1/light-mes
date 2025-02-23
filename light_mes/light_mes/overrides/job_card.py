import frappe
from frappe import _
from frappe.utils import flt
from erpnext.manufacturing.doctype.job_card.job_card import JobCard

class CustomJobCard(JobCard):
    @property
    def custom_sent_qty(self):
        """获取委外发出数量"""
        if not self.operation_id:
            return 0
            
        sent_qty = frappe.db.get_value(
            "Work Order Operation",
            self.operation_id,
            "custom_sent_qty"
        ) or 0
        return sent_qty
    
    @property
    def custom_received_qty(self):
        """获取委外入库数量"""
        if not self.operation_id:
            return 0
            
        received_qty = frappe.db.get_value(
            "Work Order Operation",
            self.operation_id,
            "custom_received_qty"
        ) or 0
        return received_qty
    
    @property
    def custom_scrapped_qty(self):
        """获取委外废品数量"""
        if not self.operation_id:
            return 0
            
        scrapped_qty = frappe.db.get_value(
            "Work Order Operation",
            self.operation_id,
            "custom_scrapped_qty"
        ) or 0
        return scrapped_qty

    @property
    def custom_wip_qty(self):
        """获取在制品入库数量"""
        if not self.operation_id:
            return 0
            
        wip_qty = frappe.db.get_value(
            "Work Order Operation",
            self.operation_id,
            "custom_wip_qty"
        ) or 0
        return wip_qty