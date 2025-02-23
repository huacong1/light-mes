# Copyright (c) 2025, qiushike and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class WipTransfer(Document):
	pass

@frappe.whitelist()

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
