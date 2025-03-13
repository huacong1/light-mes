frappe.ui.form.on('Employee Group', {
	setup(frm) {
        frm.set_query("employee", "employee_list", () => {
			return {
				query: "zelin_jc_ws.api.employee_query"
			};
		});  
    }
})