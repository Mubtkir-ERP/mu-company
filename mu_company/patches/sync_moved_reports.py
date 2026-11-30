import frappe

REPORTS = [
	"all_tax_report",
	"custom_general_ledger",
	"customer_balances_by_sales_person",
	"sales_invoice_with_payment",
	"shift_sales",
]


def execute():
	for report in REPORTS:
		frappe.reload_doc("mu_company", "report", report, force=True)
	frappe.clear_cache()
