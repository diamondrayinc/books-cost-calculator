"""Content for Books Cost Calculator (traffic build #8). Every factual statement cites an official source in SRC.
Prices live in prices.json (weekly refresh), not here."""
import json, os
PRICES = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "prices.json")))
CHECKED = PRICES["checked"]
CHECKED_TXT = "November 20, 2026"
OPERATOR = "Diamond Ray Inc"
EMAIL = "support@liteflow.app"
BUCKFIX = "https://buckfix.liteflow.app"
DECODER = "https://decline-decoder.pages.dev"

SRC = {k: (v["title"], v["url"], v["publisher"]) for k, v in PRICES["sources"].items()}
SRC.update({
    "qbd_stopsell_blog": ("QuickBooks Desktop to stop selling to new U.S. subscribers", "https://quickbooks.intuit.com/r/whats-new/quickbooks-desktop-stop-sell/", "Intuit (QuickBooks Blog, updated March 26, 2026)"),
    "intuit_move": ("Move your QuickBooks Desktop company file to QuickBooks Online", "https://quickbooks.intuit.com/learn-support/en-us/help-article/import-export-data-files/move-quickbooks-desktop-file-quickbooks-online/L6af3Z0Fb_US_en_US", "Intuit (help article, updated November 5, 2026)"),
    "intuit_expect": ("Learn how features and data transfer from QuickBooks Desktop to QuickBooks Online", "https://quickbooks.intuit.com/learn-support/en-us/help-article/import-export-data-files/expect-switch-quickbooks-desktop-quickbooks-online/L0dEyNosU_US_en_US", "Intuit (help article, updated November 5, 2026)"),
    "xero_vs_qb": ("Xero vs QuickBooks: Explore our QuickBooks alternative", "https://www.xero.com/us/versus/quickbooks-alternative/", "Xero"),
    "zoho_migration": ("Free data migration from QuickBooks or Xero", "https://www.zoho.com/us/books/migration.html", "Zoho"),
    "wave_switch": ("Switch to Wave from QuickBooks", "https://support.waveapps.com/hc/en-us/articles/32526944035092-Switch-to-Wave-from-Quickbooks", "Wave Help Center (updated November 7, 2026)"),
})

DISCLAIMER = ("Not accounting or tax advice. Prices are US list prices read from each vendor's public pricing page on the date shown, "
              "and they can change at any time. Your own price may differ because of promotions, discounts, taxes or add-ons. "
              "Confirm prices with the vendor and confirm any switch with your accountant.")
TRADEMARKS = ("QuickBooks and Intuit are trademarks of Intuit Inc. Xero, Zoho and Wave are trademarks of their respective owners. "
              "We use the names only to identify the products. We're not affiliated with, endorsed by or sponsored by Intuit, Xero, Zoho or Wave.")

# --- Facts (text, [source ids]) -------------------------------------------------------------
FACT_INCREASE = [
    ("Intuit says the monthly subscription prices for QuickBooks Online Essentials, Plus and Advanced change for renewals on or after August 1, 2026.", ["qbo_changes"]),
    ("Intuit says pricing for QuickBooks Free, Lite, Ledger and Simple Start stays the same.", ["qbo_changes"]),
    ("For recent subscribers, Intuit says the price stays the same for the first six months, and the new price starts with the seventh invoice.", ["qbo_changes"]),
    ("Intuit says the exact date of the change depends on each subscription, and that promotional pricing is honored until the promotion ends. After that, the new price applies.", ["qbo_changes"]),
    ("In the same update, Intuit says Bill Pay Elite is included in Advanced and is a $45/mo add-on for Simple Start, Essentials and Plus.", ["qbo_changes"]),
    ("Intuit also says enhanced inventory is included in Plus and Advanced, and is a $40/mo add-on for Simple Start and Essentials.", ["qbo_changes"]),
]
FACT_DESKTOP = [
    ("Intuit stopped selling new US subscriptions of QuickBooks Desktop Pro Plus, Premier Plus, Mac Plus and Desktop Enhanced Payroll after September 30, 2024.", ["qbd_stopsell", "qbd_stopsell_blog"]),
    ("Intuit says existing Desktop Plus and Desktop Payroll subscribers can keep renewing, and it continues to provide security updates, product updates and support for them.", ["qbd_stopsell"]),
    ("Intuit says QuickBooks Desktop Enterprise isn't affected and can still be bought and renewed. The change applies to the US only.", ["qbd_stopsell"]),
]
NO_HISTORY = ("Intuit's announcement doesn't list the old prices, and the figures in third-party articles don't agree with each other, "
              "so we don't publish a before-and-after table. Your own invoice is the most reliable record of what you paid.")

# --- Migration facts --------------------------------------------------------------------------
MIG_QBO = [
    ("Intuit's help article says you can move a Desktop company file with the migration tool in QuickBooks Desktop or with the online migration tool.", ["intuit_move"]),
    ("You can bring all your company data (lists and full transaction history) or only lists and balances, which Intuit suggests for a very large file.", ["intuit_move"]),
    ("Intuit warns that if your QuickBooks Online company already has data, the move can replace it, and that can't be undone.", ["intuit_move"]),
    ("Users don't move with the file. You invite them again in QuickBooks Online.", ["intuit_expect"]),
    ("Bank and credit card connections don't move, for security reasons. You reconnect them.", ["intuit_expect"]),
    ("Inventory starts fresh on your migration date, using first in, first out (FIFO) from then on.", ["intuit_expect"]),
    ("Accrual-basis profit and loss and balance sheet totals should match after the move. Intuit says cash-basis reports may differ.", ["intuit_expect"]),
    ("QuickBooks Online has one default Accounts Receivable account and one Accounts Payable account. The last ones you used in Desktop become the defaults.", ["intuit_expect"]),
    ("If you move from Desktop Payroll to QuickBooks Workforce, Intuit says employees and this year's payroll come across, with this year's paychecks arriving as regular checks plus year-to-date totals.", ["intuit_expect"]),
]
MIG_XERO = [
    ("Xero describes three steps: pick a conversion date, bring your data across, then book setup help.", ["xero_vs_qb"]),
    ("Xero suggests a conversion date on the first day of a month, ideally the start of your fiscal year or sales tax period.", ["xero_vs_qb"]),
    ("A Xero partner can move your QuickBooks data with Jet Convert, Xero's migration partner, including current and previous fiscal year transactions. Or you can import your chart of accounts and contacts yourself and add any unpaid invoices and bills.", ["xero_vs_qb"]),
    ("Xero points to a step-by-step conversion guide on Xero Central for the full process.", ["xero_vs_qb"]),
    ("Xero says all its plans include unlimited general users at no extra cost.", ["xero_users"]),
]
MIG_ZOHO = [
    ("Zoho's migration page offers free migration from QuickBooks Online, QuickBooks Desktop or Xero to Zoho Books, through a request form.", ["zoho_migration"]),
    ("The page also offers a free migration consultation and links to a step-by-step migration guide.", ["zoho_migration"]),
    ("Zoho Books prices exclude local taxes, and the Free plan is for businesses with revenue under $50K for the financial year.", ["zoho_pricing"]),
]
MIG_WAVE = [
    ("Wave's help article says Wave doesn't carry over QuickBooks transaction history, so keep a copy of your QuickBooks data for your records.", ["wave_switch"]),
    ("Wave says to recreate unpaid invoices and bills in Wave first, so balances aren't counted twice.", ["wave_switch"]),
    ("Wave says to run two trial balance reports in QuickBooks: one for the full fiscal year, then another after deleting outstanding invoices and bills.", ["wave_switch"]),
    ("Then you enter your account balances in Wave as a journal entry from the latest trial balance, and compare Wave's trial balance with the first QuickBooks report.", ["wave_switch"]),
    ("Wave mentions Wave Advisors for personalized help moving your bookkeeping.", ["wave_switch"]),
]

# Generic checklist (our own practical steps, labeled as such)
CHECK_BEFORE = [
    "Write down what you pay now: plan, add-ons, payroll and per-employee fees, from your latest invoice.",
    "Pick a cutover date with your accountant, such as the start of a month, quarter or fiscal year.",
    "Export and save reports for every year you need to keep: profit and loss, balance sheet, trial balance, general ledger, AR and AP aging, and sales tax liability.",
    "Export your lists: customers, vendors (with 1099 details), items or products, and the chart of accounts.",
    "List open items: unpaid invoices, unpaid bills, undeposited funds and uncleared transactions.",
    "List everything connected to QuickBooks: bank feeds, payment processor, payroll, apps and integrations.",
    "Check how long you can still view or export data after cancelling, in your current plan's cancellation terms.",
]
CHECK_DURING = [
    "Set up the new company: chart of accounts, sales tax settings, invoice templates and users.",
    "Bring data across with the vendor's tool, a migration partner or a manual import (see the vendor steps on this page).",
    "Enter opening balances as of the cutover date if history isn't moving.",
    "Recreate open invoices and bills so customers and vendors see the right balances.",
    "Reconnect bank and credit card feeds, then the payment processor and apps.",
    "If payroll moves too, plan the date with your accountant and the payroll provider so tax filings stay clean.",
]
CHECK_AFTER = [
    "Compare the trial balance and balance sheet in both systems as of the cutover date.",
    "Reconcile each bank account for the first month in the new system.",
    "Send a test invoice and record a test payment.",
    "Keep your old QuickBooks exports somewhere safe for as long as your accountant says to keep records.",
    "Cancel the old subscription only after everything ties out, and note the cancellation confirmation.",
]
