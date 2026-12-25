# Copyright (c) 2026, Frappe Technologies Pvt. Ltd. and contributors
# For license information, please see license.txt

from frappe import _
import frappe


def execute(filters=None):
    return get_columns(), get_data()


def execute_snapshot_report(filters: dict | None = None):
    """Return columns and data for the report.

    This is the main entry point for snapshot report. When 'Synced
    Report' is enabled in report, framework will call this method
    every time the report is refreshed or a filter is updated. It
    accepts the same filters as normal execute. But a utility method -
    get_latest_sync, is also imported.

    """
    from frappe.database.duckdb.database import get_latest_sync

    return get_columns(), get_data()


def get_columns() -> list[dict]:
    return [
        {
            "label": _("Posting Date"),
            "fieldname": "posting_date",
            "fieldtype": "Date",
            "width": 100,
        },
        {
            "label": _("Due Date"),
            "fieldname": "due_date",
            "fieldtype": "Date",
            "width": 100,
        },
        {
            "label": _("Sales Invoice"),
            "fieldname": "sales_invoice",
            "fieldtype": "Link",
            "options": "Sales Invoice",
            "width": 100,
        },
        {
            "label": _("Bill Number"),
            "fieldname": "custom_bill_number",
            "fieldtype": "Data",
            "width": 75,
        },
        {
            "label": _("Customer"),
            "fieldname": "customer",
            "fieldtype": "Link",
            "options": "Customer",
            "width": 175,
        },
        {
            "label": _("% Delivered"),
            "fieldname": "per_delivered",
            "fieldtype": "Float",
            "precision": 2,
            "width": 75,
        },
        {
            "label": _("% Paid"),
            "fieldname": "per_paid",
            "fieldtype": "Float",
            "precision": 2,
            "width": 75,
        },
        {
            "label": _("Grand Total"),
            "fieldname": "grand_total",
            "fieldtype": "Currency",
            "width": 150,
        },
        {
            "label": _("Paid"),
            "fieldname": "paid",
            "fieldtype": "Currency",
            "width": 150,
        },
        {
            "label": _("Balance"),
            "fieldname": "balance",
            "fieldtype": "Currency",
            "width": 150,
        },
    ]


def get_data(filters: dict | None = None) -> list[list]:

    cust_data = {}
    cust_totals = {}

    sales_invoice_data = frappe.get_all(
        "Sales Order",
        filters={
            "origin_sales_invoice": ["is", "set"],
            # "per_delivered": [">", "0"]
        },
        fields=["origin_sales_invoice", "custom_bill_number", "per_delivered"],
    )

    for si_data in sales_invoice_data:
        si = frappe.db.get_value(
            "Sales Invoice",
            si_data.origin_sales_invoice,
            [
                "customer",
                "posting_date",
                "due_date",
                "grand_total",
                "outstanding_amount",
            ],
            as_dict=True,
        )

        paid_amount = si.grand_total - si.outstanding_amount
        if si.grand_total == 0:
            per_paid = 0
        else:
            per_paid = 100 * paid_amount / si.grand_total

        if si.customer not in cust_totals:
            cust_totals[si.customer] = {
                "grand_total": 0,
                "outstanding_amount": 0,
                "paid_amount": 0,
            }

        cust_totals[si.customer]["grand_total"] += si.grand_total
        cust_totals[si.customer]["outstanding_amount"] += si.outstanding_amount
        cust_totals[si.customer]["paid_amount"] += paid_amount

        if si.customer not in cust_data:
            cust_data[si.customer] = []

        cust_data[si.customer].append(
            [
                si.posting_date,
                si.due_date,
                si_data.origin_sales_invoice,
                si_data.custom_bill_number,
                si.customer,
                si_data.per_delivered,
                per_paid,
                si.grand_total,
                paid_amount,
                si.outstanding_amount,
            ]
        )

    data = []
    
    for c in cust_data:
        data.extend(cust_data[c])
        data.append([
            None,
            None,
            None,
            None,
            None,
            None,
            None,
            cust_totals[c]["grand_total"],
            cust_totals[c]["paid_amount"],
            cust_totals[c]["outstanding_amount"],
        ])
        # Empty Row
        data.append([None, None, None, None, None, None, None, None, None, None])

    return data
