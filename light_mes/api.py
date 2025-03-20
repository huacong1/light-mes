import frappe
from frappe.desk.reportview import get_filters_cond
from erpnext.controllers.queries import get_fields
import json


@frappe.whitelist()
def has_enable_workstation_employee_group_link():
    return get_cached_value("enable_workstation_employee_group_link")

def get_cached_value(key, settings='Light Mes Settings'):
    def get_value():
        return frappe.db.get_single_value(settings, key)

    return frappe.cache().get_value(key, get_value)

@frappe.whitelist()
def get_employee_list(workstation):
    emp_list = frappe.get_all("Employee Group",
        filters = {"workstation": workstation},
        fields = '`tabEmployee Group Table`.employee'
    )
    return emp_list

# searches for active employees
@frappe.whitelist()
@frappe.validate_and_sanitize_search_inputs
def employee_query(doctype, txt, searchfield, start, page_len, filters):
	doctype = "Employee"
	conditions = []
	fields = get_fields(doctype, ["name", "employee_name"])

	return frappe.db.sql(
		"""select {fields} from `tabEmployee`
		where status in ('Active', 'Suspended')
			and docstatus < 2
			and ({key} like %(txt)s
				or employee_name like %(txt)s)
			{fcond}
		order by
			(case when locate(%(_txt)s, name) > 0 then locate(%(_txt)s, name) else 99999 end),
			(case when locate(%(_txt)s, employee_name) > 0 then locate(%(_txt)s, employee_name) else 99999 end),
			idx desc,
			name, employee_name
		limit %(page_len)s offset %(start)s""".format(
			**{
				"fields": ", ".join(fields),
				"key": searchfield,
				"fcond": get_filters_cond(doctype, filters, conditions),
				#"mcond": get_match_cond(doctype), 去掉user permission 过滤条件限制
			}
		),
		{"txt": "%%%s%%" % txt, "_txt": txt.replace("%", ""), "start": start, "page_len": page_len},
	)


@frappe.whitelist()
def generate_tracking_numbers(work_order, count=1):
    """
    为工单生成多个追踪号
    """
    count = int(count)
    current_tracking_number = frappe.db.get_value("Tracking Number",
        {
            "work_order": work_order,
            "is_parent_tracking_number": 0
        },
        "max(name)"
    )
    start_number = 0 if not current_tracking_number else int(current_tracking_number[-3:])
    if (start_number + count)>1000:
        frappe.throw(_("{0} over max allowed 1000").format((start_number + count)))
    tracking_numbers = []    
    for i in range(1, count + 1):
        doc = frappe.get_doc({
            "doctype": "Tracking Number",
            "work_order": work_order,
            "tracking_number": f"{work_order}-{str(start_number+i).zfill(3)}"
        }).insert()
        tracking_numbers.append(doc.name)

    return tracking_numbers

@frappe.whitelist()
def generate_combined_tracking_numbers(work_order, tracking_details):
    """
    按合并序号生成合并后的追踪号,合并后的追踪号工单号-Lxxx,加一个L前缀以区别于
    """
    
    tracking_details = json.loads(tracking_details)
    tracking_details.sort(key=lambda row: row["combine_id"])

    current_tracking_number = frappe.db.get_value("Tracking Number",
        {
            "work_order": work_order,
            "is_parent_tracking_number": 1
        },
        "max(name)"
    )
    start_number = 0 if not current_tracking_number else int(current_tracking_number[-3:])
    count = len(tracking_details)
    if (start_number + count) > 1000:
        frappe.throw(_("{0} over max allowed 1000").format((start_number + count)))
    
    current_combine_id = None
    current_parent_tracking_number = None
    for (i, row) in enumerate(tracking_details):        
        if not row.get("combine_id"): continue
        if row.get("combine_id") != current_combine_id:
            current_combine_id = row.get("combine_id")
            doc = frappe.get_doc({
                "doctype": "Tracking Number",
                "work_order": work_order,
                "is_parent_tracking_number": 1,
                # 工单与流水号之间的连接符由- 改为了 . , 以示两者的区别
                "tracking_number": f"{work_order}.{str(start_number+i+1).zfill(3)}"
            }).insert()
            current_parent_tracking_number = doc.name
            row["parent_tracking_number"] = current_parent_tracking_number
            combined_tracking_numbers = []
            for d in tracking_details[i:]:
                if d.get('combine_id') == current_combine_id:
                    combined_tracking_numbers.append(d.get('tracking_number'))
                else:
                    break
            frappe.db.set_value("Tracking Number", 
                {
                    "name": ("in", combined_tracking_numbers)
                }, 
                "parent_tracking_number", doc.name
            )
        else:
            row["parent_tracking_number"] = current_parent_tracking_number
    
    return tracking_details

@frappe.whitelist()
def is_work_order_first_operation(work_order, operation_id):
    work_order_doc = frappe.get_doc("Work Order", work_order)
    if work_order_doc.operations:
        return work_order_doc.operations[0].name == operation_id

@frappe.whitelist()
def generate_tracking_number_qr_code(tracking_number):
    import json, hashlib
    from erpnext_qrcode.qrcode_generator import generate_qr_code

    return generate_qr_code(json.dumps(tracking_number))