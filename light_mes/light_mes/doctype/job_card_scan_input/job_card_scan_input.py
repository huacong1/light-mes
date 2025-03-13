# Copyright (c) 2025, qiushike and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from erpnext.controllers.queries import employee_query as standard_employee_query


class JobCardScanInput(Document):
	@frappe.whitelist()
	def get_tracking_number(self):
		work_order = frappe.db.get_value("Tracking Number", self.tracking_number, "work_order")
		if not work_order:
			frappe.throw(_("tracking number {0} is not valid").format(self.tracking_number))
		if not self.work_order:					
			self.work_order = work_order
		# 追踪号不属于当前工单，则返回工单号	
		if self.work_order != work_order:
			return work_order
		# 检查是否属性当前工序
		existing_operation = self.operation
		self.get_work_order_next_operations()
		if existing_operation and self.operation != existing_operation:
			frappe.throw(_("tracking number {0} operation {1} not current operation {2}").format(
				self.tracking_number, self.operation, existing_operation))		
		self.append('tracking_details', {
			"tracking_number": self.tracking_number
		})

	@frappe.whitelist()
	def get_work_order_next_operations(self):
		"""
		返回下一个或多个待完成工序
		"""
		if self.work_order:
			work_order_doc = frappe.get_doc("Work Order", self.work_order)
			operations = [] 
			sequence_id = None
			for row in work_order_doc.operations:
				if sequence_id:
					if row.sequence_id == sequence_id:
						operations.append(row.operation)
					elif row.sequence_id > sequence_id:
						break
				elif (row.completed_qty + row.process_loss_qty) < work_order_doc.qty:
					operations.append(row.operation)
					self.operation = row.operation
					self.dynamic_fields = frappe.db.get_value("Operation", row.operation, "dynamic_fields")
					job_card_values = frappe.db.get_value("Job Card", {
						"operation_id": row.name,
						"docstatus": 0
					}, ["name", "for_quantity"])
					if job_card_values:
						(self.job_card, self.for_quantity) = job_card_values					
					sequence_id = row.sequence_id					
					if not sequence_id:
						break
			return operations

	@frappe.whitelist()
	def update_job_card(self):
		job_card_doc = frappe.get_doc("Job Card", self.job_card)
		job_card_doc.update({
			"workstation": self.workstation,
		})
		job_card_doc.time_logs=[]
		job_card_doc.employee = []
		job_card_doc.tracking_details = []

		for row in self.tracking_details:
			job_card_doc.append("tracking_details", row)
		if self.employee:
			job_card_doc.append("employee", {
				"employee": self.employee
			})
		job_card_doc.append("time_logs", {
			"completed_qty": self.completed_qty
		})
		job_card_doc.save()


@frappe.whitelist()
def get_tracking_numbers(work_order, operation):
	#获取当前工序的上一个工序
	work_order_doc = frappe.get_doc("Work Order", work_order)
	prev_operation = None
	operation_in_work_order = False
	for (idx, row) in enumerate(work_order_doc.operations):
		if row.operation == operation:
			operation_in_work_order = True
			if idx:
				prev_operation = work_order_doc.operations[idx-1].operation
				break
	if not operation_in_work_order:
		frappe.throw(_("Operation {0} not in work order {1}").format(operation, work_order))
	elif not prev_operation:
		frappe.throw(_("Operation {0} in work order {1} is first operation, please go to job card directly").format(operation, work_order))
	elif prev_operation:
		# 获取前工序已报工，本工序尚未报工的追踪号
		jc_prev = frappe.qb.DocType("Job Card").as_("jc_prev")
		td_prev = frappe.qb.DocType("Tracking Detail").as_("td_prev")
		jc_cur = frappe.qb.DocType("Job Card").as_("jc_cur")
		td_cur = frappe.qb.DocType("Tracking Detail").as_("td_cur")

		sub_query = frappe.qb.from_(td_cur
		).join(jc_cur
		).on(jc_cur.name == td_cur.parent
		).where(			
			(jc_cur.work_order == work_order) &
			(jc_cur.docstatus<2) &
			(jc_cur.operation == operation) 			
		).select(td_cur.tracking_number)

		data = frappe.qb.from_(jc_prev
		).join(td_prev
		).on(jc_prev.name == td_prev.parent
		).where(
			(jc_prev.work_order == work_order) &
			(jc_prev.operation == prev_operation) &
			(jc_prev.docstatus == 1) &
			(td_prev.tracking_number.notin(sub_query))
		).select(td_prev.tracking_number
		).run(as_dict=1)

		return data

@frappe.whitelist()
@frappe.validate_and_sanitize_search_inputs
def defect_code_query(doctype, txt, searchfield, start, page_len, filters):
	operation = filters.get("operation")
	
	table = frappe.qb.DocType("Operation Assigned Defect Code")

	query = frappe.qb.from_(table
	).select(
		table.defect_code
	).where(
		(table.parent == operation)
	)
	if txt:
		query = query.where(table.defect_code.contains(txt))
	
	data = query.run()

	return data

@frappe.whitelist()
@frappe.validate_and_sanitize_search_inputs
def employee_query(doctype, txt, searchfield, start, page_len, filters):
	operation = filters.pop("operation", "")

	table = frappe.qb.DocType("Operation Assigned Employee")
	
	allowed_employees = frappe.qb.from_(table
	).select(table.employee
	).where(table.parent == operation
	).run(pluck="employee")
	if allowed_employees:
		filters["name"] = ["in", allowed_employees]
	return standard_employee_query(doctype=doctype, txt=txt, 
		searchfield=searchfield, start=start, page_len=page_len, filters=filters)