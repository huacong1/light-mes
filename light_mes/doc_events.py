import frappe
from light_mes.api import has_enable_workstation_employee_group_link


def job_card_before_insert(doc, method):
    if has_enable_workstation_employee_group_link():
        emp_list = frappe.get_all("Employee Group",
            filters = {"workstation": doc.workstation},
            fields = '`tabEmployee Group Table`.employee',
            as_list = 1
        )
        for emp in emp_list:
            doc.append("employee",
                {
                    "parenttype": "Job Card",
                    "parentfield": "employee",
                    "employee": emp[0]
                }
            )    