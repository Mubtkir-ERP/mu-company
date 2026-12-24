import frappe
from frappe.model.document import Document

LAYOUT_FIELDTYPES = {"Section Break", "Column Break", "Tab Break", "HTML", "Button"}
CORE_ALWAYS_VISIBLE_FIELDS = {
	"naming_series",
	"customer",
	"customer_name",
	"mobile_no",
	"enable_whatsapp_alerts",
	"service_type",
	"item",
	"subscription_type",
	"subscription_status",
	"billing_period",
	"duration_months",
	"amount",
	"start_date",
	"end_date",
	"notes",
	"last_whatsapp_sent_on",
	"last_whatsapp_type",
}


class SubscriptionService(Document):
	@frappe.whitelist()
	def populate_default_fields(self):
		"""Append any configurable Service Subscription fields not yet in field_rules."""
		meta = frappe.get_meta("Service Subscription")
		existing = {row.fieldname for row in self.field_rules}
		added = 0

		for df in meta.fields:
			if df.fieldtype in LAYOUT_FIELDTYPES:
				continue
			if df.fieldname in CORE_ALWAYS_VISIBLE_FIELDS or df.fieldname in existing:
				continue
			self.append(
				"field_rules",
				{
					"fieldname": df.fieldname,
					"field_label": df.label or df.fieldname,
					"is_visible": 0,
					"is_mandatory": 0,
					"send_in_whatsapp": "No",
				},
			)
			added += 1

		return {"added": added, "total": len(self.field_rules)}
