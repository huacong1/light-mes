# Copyright (c) 2025, qiushike and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe import _
from light_mes.light_mes.overrides.work_order import create_job_card


class WipTransfer(Document):
	def validate(self):
		self.validate_transfer_qty()
	
	def validate_transfer_qty(self):
		"""校验发料数量"""
		if self.type == "Send to Supplier":
			for item in self.wip_transfer_item:
				# 获取工单信息
				job_card = frappe.get_doc("Job Card", item.job_card)
				work_order = frappe.get_doc("Work Order", job_card.work_order)
				
				# 获取当前工序和上工序信息
				current_operation = None
				prev_operation = None
				
				# 先找到当前工序
				for op in work_order.operations:
					if op.operation == job_card.operation:
						current_operation = op
						break
				
				if not current_operation:
					continue
				
				# 根据idx找到上一道工序
				if current_operation.idx > 1:  # 如果不是第一道工序
					for op in work_order.operations:
						if op.idx == current_operation.idx - 1:
							prev_operation = op
							break
				
				if prev_operation and prev_operation.custom_enable_wip_receipt:
					# 获取当前工序已发料数量
					sent_qty = frappe.db.get_value(
						"Work Order Operation",
						current_operation.name,
						"custom_sent_qty"
					) or 0
					
					# 获取上工序WIP入库数量
					prev_wip_qty = frappe.db.get_value(
						"Work Order Operation", 
						prev_operation.name,
						"custom_wip_qty"
					) or 0
					
					if (sent_qty + item.qty) > prev_wip_qty:
						frappe.throw(
							_("Row #{0}: Total sent quantity ({1}) cannot exceed WIP receipt quantity ({2}) of previous operation ({3})")
							.format(
								item.idx, 
								sent_qty + item.qty, 
								prev_wip_qty,
								prev_operation.operation
							)
						)

	def on_submit(self):
		self.update_job_card_and_work_order()
		
	def on_cancel(self):
		self.update_job_card_and_work_order()

	def update_job_card_and_work_order(self):
		"""更新加工单和工单数据"""
		for item in self.wip_transfer_item:
			job_card = frappe.get_doc("Job Card", item.job_card)
			work_order = frappe.get_doc("Work Order", item.work_order)
			
			qty = item.qty if self.docstatus == 1 else -item.qty
			scrap_qty = item.scrap_qty if self.docstatus == 1 else -item.scrap_qty
			
			# 找到对应的工序
			for operation in work_order.operations:
				if operation.name == job_card.operation_id:
					if self.type == "Receive from Workshop":
						# 更新工序WIP入库数量
						operation.custom_wip_qty = (operation.custom_wip_qty or 0) + qty
						# 更新工序废品数量
						operation.custom_scrapped_qty = (operation.custom_scrapped_qty or 0) + scrap_qty
						# 保存工单以更新工序数据
						work_order.save()
						
					elif self.type == "Send to Supplier":
						# 更新工序委外发料数量
						operation.custom_sent_qty = (operation.custom_sent_qty or 0) + qty
						# 保存工单以更新工序数据
						work_order.save()
						
					elif self.type == "Receive from Supplier":
						# 更新工序委外入库数量
						operation.custom_received_qty = (operation.custom_received_qty or 0) + qty
						# 更新工序废品数量
						operation.custom_scrapped_qty = (operation.custom_scrapped_qty or 0) + scrap_qty
						# 保存工单以更新工序数据
						work_order.save()
						
						if self.docstatus == 1:
							# 提交加工单
							job_card.submit()
							
							# 如果还有剩余数量,创建新的加工单
							remaining_qty = job_card.for_quantity - job_card.custom_received_qty
							if remaining_qty > 0:
								
								# 创建新的加工单
								new_job_card = create_job_card(
									work_order=work_order,
									row={
										"name": operation.name,
										"operation": job_card.operation,
										"workstation": job_card.workstation,
										"workstation_type": job_card.workstation_type,
										"hour_rate": job_card.hour_rate,
										"serial_no": job_card.serial_no,
										"sequence_id": job_card.sequence_id,
										"job_card_qty": remaining_qty,
										"wip_warehouse": job_card.wip_warehouse,
										"source_warehouse": getattr(operation, 'source_warehouse', None),
										"custom_is_subcontracting": job_card.custom_is_subcontracting,
										"custom_supplier": job_card.custom_supplier,
										"custom_service_price": job_card.custom_service_price,
										"custom_enable_wip_receipt": job_card.custom_enable_wip_receipt
									},
									auto_create=True
								)
					break
			

@frappe.whitelist()
@frappe.validate_and_sanitize_search_inputs
def get_subcontracting_suppliers(doctype, txt, searchfield, start, page_len, filters):
	"""获取在草稿加工单中的供应商列表"""
	return frappe.db.sql("""
		SELECT DISTINCT custom_supplier 
		FROM `tabJob Card`
		WHERE docstatus = 0 
		AND company = %(company)s
		AND custom_supplier IS NOT NULL
		AND custom_supplier LIKE %(txt)s
	""", {
		'company': filters.get('company'),
		'txt': '%%%s%%' % txt
	})
