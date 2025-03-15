# Copyright (c) 2024, Vnimy and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.custom.doctype.custom_field.custom_field import create_custom_field


custom_fields = {
	'enable_tracking_number': [
		{
			"doctype": "Custom Field",
			"dt": "Job Card",
			"fieldname": "tracking_number",
			"fieldtype": "Data",
			"insert_after": "employee",
			"label": "Scan Tracking Number",
			"modified": "2025-03-12 22:12:02.049024",
			"name": "Job Card-scan_tracking_number"
		},
		{
			"doctype": "Custom Field",
			"dt": "Job Card",
			"fieldname": "tracking_details",
			"fieldtype": "Table",
			"options": "Tracking Detail",
			"insert_after": "scan_tracking_number",
			"label": "Tracking Details",
			"modified": "2025-03-12 22:12:02.049024",
			"name": "Job Card-tracking_details"
		}
	],
	'enable_meter_per_roll': [
		{
			"doctype": "Custom Field",
			"dt": "Work Order",
			"fieldname": "meter_per_roll",
			"fieldtype": "Int",
			"insert_after": "produced_qty",
			"depends_on": "eval:doc.stock_uom=='米'",
			"read_only": 1,
			"label": "Meter Per Roll",
			"modified": "2025-03-15 22:12:02.049024",
			"name": "Work Order-meter_per_roll"
		}
	],	
	"enable_workstation_employee_group_link":[
		{
			"doctype": "Custom Field",
			"dt": "Employee Group",
			"fieldname": "workstation",
			"fieldtype": "Link",
			"options": "Workstation",
			"insert_after": "employee_group_name",
			"label": "Workstation",
			"modified": "2025-03-11 22:15:02.049023",
			"name": "Employee Group-workstation"
		}
	]
}


class LightMesSettings(Document):
	def on_update(self):
		before_save = self.get_doc_before_save()
		for key in custom_fields.keys():
			if (not before_save or before_save.get(key) != self.get(key)):
				frappe.cache().delete_value(key)
				if self.get(key):
					self.create_custom_fields(key)
				else:
					self.remove_custom_fields(key)		

	def create_custom_fields(self, key):
		fields = custom_fields.get(key) or []
		for df in fields:
			if not frappe.db.exists('Custom Field', df.get('name')):
				create_custom_field(df.get('dt'), df, ignore_validate=True)

	def remove_custom_fields(self, key):
		fields = custom_fields.get(key) or []
		for df in fields:
			if frappe.db.exists('Custom Field', df.get('name')):
				frappe.delete_doc("Custom Field", df.get('name'))