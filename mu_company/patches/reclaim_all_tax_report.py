import frappe

REPORTS = [
	("All Tax Report", "all_tax_report"),
	("Custom General Ledger", "custom_general_ledger"),
	("Customer Balances by Sales Person", "customer_balances_by_sales_person"),
	("Sales Invoice with Payment", "sales_invoice_with_payment"),
	("Shift Sales", "shift_sales"),
]


def execute():
	for report_name, folder in REPORTS:
		module = frappe.db.get_value("Report", report_name, "module")
		if module and module != "Mu Company":
			frappe.delete_doc(
				"Report",
				report_name,
				ignore_permissions=True,
				force=True,
				delete_permanently=True,
			)
		frappe.reload_doc("mu_company", "report", folder, force=True)

	frappe.clear_cache()
