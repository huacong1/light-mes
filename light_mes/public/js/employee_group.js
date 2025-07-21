frappe.ui.form.on('Employee Group', {
	setup(frm) {
        frm.set_query("employee", "employee_list", () => {
			return {
				query: "light_mes.api.employee_query"
			};
		});  
    }
})