app_name = "light_mes"
app_title = "Light Mes"
app_publisher = "qiushike"
app_description = "Light Mes for erpnext"
app_email = "qiushike1@163.com"
app_license = "mit"

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "light_mes",
# 		"logo": "/assets/light_mes/logo.png",
# 		"title": "Light Mes",
# 		"route": "/light_mes",
# 		"has_permission": "light_mes.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/light_mes/css/light_mes.css"
# app_include_js = "/assets/light_mes/js/light_mes.js"

# include js, css files in header of web template
# web_include_css = "/assets/light_mes/css/light_mes.css"
# web_include_js = "/assets/light_mes/js/light_mes.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "light_mes/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}
doctype_js = {
    "Work Order": "public/js/work_order.js",
    "Job Card": "public/js/job_card.js",
    "BOM": "public/js/bom.js",
    "Purchase Invoice": "public/js/purchase_invoice.js"
}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "light_mes/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "light_mes.utils.jinja_methods",
# 	"filters": "light_mes.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "light_mes.install.before_install"
# after_install = "light_mes.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "light_mes.uninstall.before_uninstall"
# after_uninstall = "light_mes.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "light_mes.utils.before_app_install"
# after_app_install = "light_mes.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "light_mes.utils.before_app_uninstall"
# after_app_uninstall = "light_mes.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "light_mes.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# DocType Class
# ---------------
# Override standard doctype classes

override_doctype_class = {
    "Job Card": "light_mes.light_mes.overrides.job_card.CustomJobCard",
    "BOM": "light_mes.light_mes.overrides.bom.CustomBOM",
    "Work Order": "light_mes.light_mes.overrides.work_order.CustomWorkOrder",
    "Stock Entry": "light_mes.light_mes.overrides.stock_entry.CustomStockEntry"
}

# Document Events
# ---------------
# Hook on document methods and events

doc_events = {
    "Purchase Invoice": {
        "on_submit": "light_mes.light_mes.overrides.purchase_invoice.on_submit",
        "on_cancel": "light_mes.light_mes.overrides.purchase_invoice.on_cancel"
    },
    "Stock Entry": {
        "before_save": "light_mes.light_mes.overrides.stock_entry.before_save"
    }
}

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"light_mes.tasks.all"
# 	],
# 	"daily": [
# 		"light_mes.tasks.daily"
# 	],
# 	"hourly": [
# 		"light_mes.tasks.hourly"
# 	],
# 	"weekly": [
# 		"light_mes.tasks.weekly"
# 	],
# 	"monthly": [
# 		"light_mes.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "light_mes.install.before_tests"

# Overriding Methods
# ------------------------------

override_whitelisted_methods = {
    "erpnext.manufacturing.doctype.work_order.work_order.make_job_card": 
        "light_mes.light_mes.overrides.work_order.make_job_card",
    "erpnext.manufacturing.doctype.work_order.work_order.make_work_order": 
        "light_mes.light_mes.overrides.work_order.make_work_order"
}

# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "light_mes.task.get_dashboard_data"
# }
override_doctype_dashboards = {
	"Job Card": "light_mes.light_mes.overrides.job_card_dashboard.override_job_card_dashboard",
}

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["light_mes.utils.before_request"]
# after_request = ["light_mes.utils.after_request"]

# Job Events
# ----------
# before_job = ["light_mes.utils.before_job"]
# after_job = ["light_mes.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"light_mes.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

fixtures = [
    {
        "doctype": "Custom Field",
        "filters": [
            [
                "module", "=", "Light Mes"
            ]
        ],
    },
]