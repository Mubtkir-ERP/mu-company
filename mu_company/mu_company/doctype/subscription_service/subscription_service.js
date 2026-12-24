frappe.ui.form.on("Subscription Service", {
	refresh(frm) {
		frm.add_custom_button(__("Populate Subscription Fields"), () => {
			frm.call("populate_default_fields").then((r) => {
				if (r.message) {
					frm.refresh_field("field_rules");
					frappe.show_alert({
						message: __("Added {0} fields", [r.message.added]),
						indicator: "green",
					});
				}
			});
		});
	},
});
