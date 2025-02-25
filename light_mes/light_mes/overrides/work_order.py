import frappe
from frappe import _
from frappe.utils import flt, nowdate, get_link_to_form, date_diff
from erpnext.manufacturing.doctype.work_order.work_order import (
    WorkOrder,
    validate_operation_data,
    split_qty_based_on_batch_size,
    CapacityError
)
import json

def create_job_card(work_order, row, enable_capacity_planning=False, auto_create=False):
    """重写创建加工单方法，增加自定义字段"""
    doc = frappe.new_doc("Job Card")
    doc.update(
        {
            "work_order": work_order.name,
            "workstation_type": row.get("workstation_type"),
            "operation": row.get("operation"),
            "workstation": row.get("workstation"),
            "posting_date": nowdate(),
            "for_quantity": row.get("job_card_qty") or work_order.get("qty", 0),
            "operation_id": row.get("name"),
            "bom_no": work_order.bom_no,
            "project": work_order.project,
            "company": work_order.company,
            "sequence_id": row.get("sequence_id"),
            "wip_warehouse": work_order.wip_warehouse or row.get("wip_warehouse")
            if not work_order.skip_transfer or work_order.from_wip_warehouse
            else work_order.source_warehouse or row.get("source_warehouse"),
            "hour_rate": row.get("hour_rate"),
            "serial_no": row.get("serial_no"),
            # 添加自定义字段
            "custom_enable_wip_receipt": row.get("custom_enable_wip_receipt"),
            "custom_is_subcontracting": row.get("custom_is_subcontracting"),
            "custom_supplier": row.get("custom_supplier"),
            "custom_service_price": row.get("custom_service_price")
        }
    )

    if work_order.transfer_material_against == "Job Card" and not work_order.skip_transfer:
        doc.get_required_items()

    if auto_create:
        doc.flags.ignore_mandatory = True
        if enable_capacity_planning:
            doc.schedule_time_logs(row)

        doc.insert()
        frappe.msgprint(_("Job card {0} created").format(get_link_to_form("Job Card", doc.name)), alert=True)

    if enable_capacity_planning:
        # automatically added scheduling rows shouldn't change status to WIP
        doc.db_set("status", "Open")

    return doc

class CustomWorkOrder(WorkOrder):
    def set_work_order_operations(self):
        """重写设置生产工单工序方法，增加自定义字段"""
        def _get_operations(bom_no, qty=1):
            data = frappe.get_all(
                "BOM Operation",
                filters={"parent": bom_no},
                fields=[
                    "operation",
                    "description",
                    "workstation",
                    "idx",
                    "workstation_type",
                    "base_hour_rate as hour_rate",
                    "time_in_mins",
                    "parent as bom",
                    "batch_size",
                    "sequence_id",
                    "fixed_time",
                    # 添加自定义字段
                    "custom_is_subcontracting",
                    "custom_enable_wip_receipt",
                    "custom_supplier",
                    "custom_service_price"
                ],
                order_by="idx",
            )

            for d in data:
                if not d.fixed_time:
                    d.time_in_mins = flt(d.time_in_mins) * flt(qty)
                d.status = "Pending"

            return data

        self.set("operations", [])
        if not self.bom_no or not frappe.get_cached_value("BOM", self.bom_no, "with_operations"):
            return

        operations = []

        if self.use_multi_level_bom:
            bom_tree = frappe.get_doc("BOM", self.bom_no).get_tree_representation()
            bom_traversal = reversed(bom_tree.level_order_traversal())

            for node in bom_traversal:
                if node.is_bom:
                    operations.extend(_get_operations(node.name, qty=node.exploded_qty / node.bom_qty))

        bom_qty = frappe.get_cached_value("BOM", self.bom_no, "quantity")
        operations.extend(_get_operations(self.bom_no, qty=1.0 / bom_qty))

        for correct_index, operation in enumerate(operations, start=1):
            operation.idx = correct_index

        self.set("operations", operations)
        self.calculate_time()

    def prepare_data_for_job_card(self, row, index, plan_days, enable_capacity_planning):
        """重写准备加工单数据的方法"""
        self.set_operation_start_end_time(index, row)

        job_card_doc = create_job_card(
            self, row, auto_create=True, enable_capacity_planning=enable_capacity_planning
        )

        if enable_capacity_planning and job_card_doc:
            row.planned_start_time = job_card_doc.scheduled_time_logs[-1].from_time
            row.planned_end_time = job_card_doc.scheduled_time_logs[-1].to_time

            if date_diff(row.planned_end_time, self.planned_start_date) > plan_days:
                frappe.message_log.pop()
                frappe.throw(
                    _(
                        "Unable to find the time slot in the next {0} days for the operation {1}..."
                    ).format(plan_days, row.operation),
                    CapacityError,
                )

            row.db_update()

@frappe.whitelist()
def make_job_card(work_order, operations):
    if isinstance(operations, str):
        operations = json.loads(operations)

    work_order = frappe.get_doc("Work Order", work_order)
    for row in operations:
        row = frappe._dict(row)
        validate_operation_data(row)
        qty = row.get("qty")
        
        # 从工单工序明细中获取自定义字段
        operation_details = None
        for op in work_order.operations:
            if op.name == row.name:  # 使用 operation_id 匹配
                operation_details = op
                break
                
        if operation_details:
            # 添加自定义字段到 row
            row.update({
                "custom_enable_wip_receipt": operation_details.custom_enable_wip_receipt,
                "custom_is_subcontracting": operation_details.custom_is_subcontracting,
                "custom_supplier": operation_details.custom_supplier,
                "custom_service_price": operation_details.custom_service_price
            })
        
        while qty > 0:
            qty = split_qty_based_on_batch_size(work_order, row, qty)
            if row.job_card_qty > 0:
                create_job_card(work_order, row, auto_create=True) 