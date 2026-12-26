import frappe
from frappe import _
from frappe.utils import today

GROUP_TO_SERVICE = {
	"مبتكر": "مبتكر ERP",
	"دفترة": "دفترة",
}


def sync_customer_tax_id(doc, method=None):
	"""Keep standard tax_id and custom_vat_registration_number synchronized on Customer."""
	if not doc.meta.has_field("custom_vat_registration_number"):
		return

	tax_id = doc.get("tax_id")
	vat_no = doc.get("custom_vat_registration_number")

	if tax_id and not vat_no:
		doc.custom_vat_registration_number = tax_id
	elif vat_no and not tax_id:
		doc.tax_id = vat_no
	elif doc.has_value_changed("tax_id") and not doc.has_value_changed("custom_vat_registration_number"):
		doc.custom_vat_registration_number = tax_id
	elif doc.has_value_changed("custom_vat_registration_number") and not doc.has_value_changed("tax_id"):
		doc.tax_id = vat_no


def create_initial_subscription(doc, method=None):
	"""Auto-create a Pending Activation Service Subscription when a Customer is onboarded from Mubtkir/Daftra signup."""
	service_name = GROUP_TO_SERVICE.get(doc.customer_group)
	if not service_name or not frappe.db.exists("Subscription Service", service_name):
		return

	if frappe.db.exists("Service Subscription", {"customer": doc.name, "service_type": service_name}):
		return

	sub = frappe.get_doc(
		{
			"doctype": "Service Subscription",
			"customer": doc.name,
			"mobile_no": doc.get("mobile_no"),
			"service_type": service_name,
			"subscription_type": "New",
			"subscription_status": "Pending Activation",
			"billing_period": "Annual",
			"start_date": today(),
			"users_count": doc.get("custom_users_count") or 0,
			"business_activity": doc.get("custom_business_activity"),
			"email": doc.get("email_id"),
			"notes": doc.get("custom_signup_notes"),
		}
	)
	sub.insert(ignore_permissions=True)


def extend_customer_dashboard(data):
	"""Show Service Subscription links in Customer dashboard."""
	data.setdefault("non_standard_fieldnames", {})
	data["non_standard_fieldnames"]["Service Subscription"] = "customer"

	for group in data.get("transactions", []):
		if group.get("label") == _("Subscriptions"):
			if "Service Subscription" not in group["items"]:
				group["items"].append("Service Subscription")
			return data

	data.setdefault("transactions", []).append(
		{
			"label": _("Subscriptions"),
			"items": ["Service Subscription"],
		}
	)
	return data
