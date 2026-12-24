from pathlib import Path

import frappe

# Each entry: (service_name, default_billing_period, [(fieldname, field_label, is_visible, is_mandatory, send_in_whatsapp), ...])
DEFAULT_SERVICES = [
	(
		"دفترة",
		"Annual",
		[
			("account_no", "رقم الحساب", 1, 0, "On Activation"),
			("support_no", "رقم الدعم", 1, 0, "On Activation"),
			("email", "البريد الإلكتروني", 1, 0, "On Activation"),
			("password", "كلمة المرور", 1, 0, "No"),
			("account_url", "رابط الحساب", 1, 0, "Always"),
			("users_count", "عدد المستخدمين", 1, 0, "No"),
			("branches_count", "عدد الفروع", 1, 0, "No"),
			("warehouses_count", "عدد المستودعات", 1, 0, "No"),
		],
	),
	(
		"مبتكر ERP",
		"Annual",
		[
			("account_no", "رقم الحساب", 1, 0, "On Activation"),
			("username", "اسم المستخدم", 1, 0, "On Activation"),
			("password", "كلمة المرور", 1, 0, "No"),
			("email", "البريد الإلكتروني", 1, 0, "On Activation"),
			("account_url", "رابط الحساب", 1, 0, "Always"),
			("quick_login_url", "رابط الدخول السريع", 1, 0, "On Activation"),
			("users_count", "عدد المستخدمين", 1, 0, "No"),
			("branches_count", "عدد الفروع", 1, 0, "No"),
			("warehouses_count", "عدد المستودعات", 1, 0, "No"),
			("additional_services", "خدمات إضافية", 1, 0, "No"),
		],
	),
	(
		"اوفيس 365",
		"Annual",
		[
			("email", "الإيميل", 1, 0, "On Activation"),
			("password", "الباسورد", 1, 0, "No"),
			("purchase_site", "موقع الشراء", 1, 0, "No"),
			("vendor_name", "اسم البائع", 1, 0, "No"),
			("devices_count", "عدد الأجهزة", 1, 0, "No"),
		],
	),
	(
		"الويندوز",
		"One-Time",
		[
			("license_key", "مفتاح الترخيص", 1, 0, "On Activation"),
			("purchase_site", "موقع الشراء", 1, 0, "No"),
			("vendor_name", "اسم البائع", 1, 0, "No"),
		],
	),
	(
		"دومين",
		"Annual",
		[
			("has_domain", "يوجد دومين", 1, 0, "No"),
			("domain_name", "الدومين", 1, 1, "Always"),
			("domain_registrar", "موقع الدومين", 1, 0, "No"),
		],
	),
	(
		"استضافة",
		"Annual",
		[
			("has_hosting", "يوجد استضافة", 1, 0, "No"),
			("domain_name", "الدومين", 1, 0, "Always"),
			("hosting_provider", "موقع الاستضافة", 1, 0, "No"),
			("hosting_type", "نوع الاستضافة", 1, 0, "No"),
			("hosting_size", "حجم الاستضافة", 1, 0, "No"),
			("has_website", "يوجد موقع", 1, 0, "No"),
			("website_type", "نوع الموقع", 1, 0, "No"),
			("emails_count", "عدد الإيميلات", 1, 0, "No"),
		],
	),
	(
		"دومين واستضافة",
		"Annual",
		[
			("has_domain", "يوجد دومين", 1, 0, "No"),
			("domain_name", "الدومين", 1, 1, "Always"),
			("domain_registrar", "موقع الدومين", 1, 0, "No"),
			("has_hosting", "يوجد استضافة", 1, 0, "No"),
			("hosting_provider", "موقع الاستضافة", 1, 0, "No"),
			("hosting_type", "نوع الاستضافة", 1, 0, "No"),
			("hosting_size", "حجم الاستضافة", 1, 0, "No"),
			("has_website", "يوجد موقع", 1, 0, "No"),
			("website_type", "نوع الموقع", 1, 0, "No"),
			("emails_count", "عدد الإيميلات", 1, 0, "No"),
		],
	),
	(
		"تصميم موقع / متجر",
		"One-Time",
		[
			("domain_name", "الدومين", 1, 0, "Always"),
			("platform_name", "اسم المنصة", 1, 0, "No"),
			("plugins_list", "أسماء الإضافات", 1, 0, "No"),
			("backup_scheduled", "جدولة النسخ الاحتياطي", 1, 0, "No"),
			("site_username", "اسم المستخدم", 1, 0, "On Activation"),
			("site_password", "كلمة المرور", 1, 0, "No"),
		],
	),
	(
		"باقة ايميلات",
		"Annual",
		[
			("domain_name", "الدومين", 1, 0, "Always"),
			("primary_email", "الإيميل الأساسي", 1, 0, "On Activation"),
			("emails_count", "عدد الإيميلات", 1, 0, "No"),
			("mail_panel_url", "رابط لوحة التحكم", 1, 0, "On Activation"),
			("mail_panel_username", "اسم المستخدم", 1, 0, "On Activation"),
			("mail_panel_password", "كلمة المرور", 1, 0, "No"),
		],
	),
	(
		"VPN",
		"Annual",
		[
			("connection_type", "نوع الربط", 1, 0, "No"),
			("connection_url", "الرابط", 1, 0, "On Activation"),
			("provider_name", "اسم مزود الخدمة", 1, 0, "No"),
			("connection_reason", "سبب الربط", 1, 0, "No"),
		],
	),
	(
		"DYNDNS",
		"Annual",
		[
			("connection_type", "نوع الربط", 1, 0, "No"),
			("connection_url", "الرابط", 1, 0, "On Activation"),
			("provider_name", "اسم مزود الخدمة", 1, 0, "No"),
			("connection_reason", "سبب الربط", 1, 0, "No"),
		],
	),
	(
		"Antivirus",
		"Annual",
		[
			("license_key", "مفتاح الترخيص", 1, 0, "On Activation"),
			("devices_count", "عدد الأجهزة", 1, 0, "No"),
		],
	),
	(
		"VPS",
		"Monthly",
		[
			("provider_name", "اسم مزود الخدمة", 1, 0, "No"),
			("vps_username", "اسم المستخدم", 1, 0, "No"),
			("vps_password", "كلمة المرور", 1, 0, "No"),
			("security_type", "نوع الحماية", 1, 0, "No"),
			("vps_payment_date", "تاريخ الدفع", 1, 0, "No"),
			("vps_service_type", "نوع الخدمة", 1, 0, "No"),
		],
	),
	(
		"التسويق",
		"Monthly",
		[
			("business_activity", "نوع النشاط", 1, 0, "No"),
			("program_name", "اسم البرنامج", 1, 0, "No"),
			("website_url", "رابط الموقع", 1, 0, "No"),
			("sales_model", "نوع البيع", 1, 0, "No"),
			("marketing_channels", "المنصات المستهدفة", 1, 0, "No"),
			("monthly_ad_budget", "الميزانية الإعلانية الشهرية", 1, 0, "No"),
			("campaign_goal", "هدف الحملة", 1, 0, "No"),
			("reporting_url", "رابط لوحة التقارير", 1, 0, "Always"),
		],
	),
	(
		"الواتساب",
		"Annual",
		[
			("whatsapp_numbers_count", "عدد الأرقام", 1, 0, "No"),
			("whatsapp_service_number", "الرقم", 1, 0, "Always"),
		],
	),
	(
		"PBX",
		"Annual",
		[
			("provider_name", "اسم مزود الخدمة", 1, 0, "No"),
			("device_type", "نوع الجهاز", 1, 0, "No"),
			("serial_number", "السيريال نمبر", 1, 0, "No"),
			("license_type", "نوع الترخيص", 1, 0, "No"),
		],
	),
	(
		"المنارة",
		"Annual",
		[
			("license_type", "نوع الترخيص", 1, 0, "No"),
			("dongle_number", "رقم الدارة", 1, 0, "No"),
			("supports_zatca_phase2", "يدعم المرحلة الثانية", 1, 0, "No"),
		],
	),
	(
		"الامين",
		"Annual",
		[
			("license_type", "نوع الترخيص", 1, 0, "No"),
			("dongle_number", "رقم الدارة", 1, 0, "No"),
			("supports_zatca_phase2", "يدعم المرحلة الثانية", 1, 0, "No"),
		],
	),
	(
		"عقد الصيانة",
		"Annual",
		[
			("pc_count", "عدد الأجهزة", 1, 0, "No"),
			("printers_count", "عدد الطابعات", 1, 0, "No"),
			("laptops_count", "عدد اللابتوب", 1, 0, "No"),
			("monitors_count", "عدد الشاشات", 1, 0, "No"),
			("software_type", "نوع البرنامج", 1, 0, "No"),
		],
	),
	(
		"خدمات محاسبية",
		"Monthly",
		[
			("program_name", "اسم البرنامج", 1, 0, "No"),
			("includes_data_entry", "إدخال بيانات", 1, 0, "No"),
			("includes_tax_filing", "رفع الإقرار الضريبي", 1, 0, "No"),
			("transfer_date", "تاريخ التحويل", 1, 0, "No"),
		],
	),
	(
		"خدمة الأتمتة",
		"Monthly",
		[
			("automation_platform", "منصة الأتمتة", 1, 0, "No"),
			("connected_systems", "الأنظمة المربوطة", 1, 0, "No"),
			("workflows_count", "عدد السيناريوهات", 1, 0, "No"),
			("automation_url", "رابط السيرفر / اللوحة", 1, 0, "On Activation"),
			("automation_hosting", "نوع الاستضافة", 1, 0, "No"),
			("automation_credentials", "بيانات الربط", 1, 0, "No"),
		],
	),
]


def seed_subscription_services():
	"""Create default Subscription Service records with their field rules if missing."""
	for service_name, period, rules in DEFAULT_SERVICES:
		if frappe.db.exists("Subscription Service", service_name):
			continue
		doc = frappe.get_doc(
			{
				"doctype": "Subscription Service",
				"service_name": service_name,
				"is_active": 1,
				"default_billing_period": period,
				"enable_whatsapp_alerts": 1,
				"reminder_days_before": 7,
				"field_rules": [
					{
						"fieldname": fn,
						"field_label": label,
						"is_visible": vis,
						"is_mandatory": reqd,
						"send_in_whatsapp": wa,
					}
					for fn, label, vis, reqd, wa in rules
				],
			}
		)
		doc.insert(ignore_permissions=True)


def execute():
	from mu_company.install import _create_missing_custom_fields

	app_dir = Path(__file__).resolve().parent.parent
	_create_missing_custom_fields(app_dir / "fixtures" / "custom_field.json")
	seed_subscription_services()
