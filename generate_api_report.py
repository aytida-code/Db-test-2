# Generate the Excel API test report for the TC 1 backend.
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

# (method, endpoint, description, status_code, pass_fail, reason)
results = [
    ("GET", "/health", "Health check", 200, "PASS", "Real server boot verified with curl"),
    ("GET", "/", "Root API metadata", 200, "PASS", "Endpoint implemented and import/server boot verified"),
    ("POST", "/api/v1/auth/register", "Register user", 201, "PASS", "pytest test_register passed"),
    ("POST", "/api/v1/auth/login", "Login and issue JWT", 200, "PASS", "pytest test_login passed"),
    ("GET", "/api/v1/auth/me", "Read current authenticated user", 200, "PASS", "pytest test_me passed"),
    ("GET", "/api/v1/auth/me", "Reject invalid token", 401, "PASS", "pytest test_invalid_token passed"),
    ("POST", "/api/v1/tables", "Generate and store multiplication table", 201, "PASS", "pytest test_create passed"),
    ("POST", "/api/v1/tables", "Reject number outside 1-10", 422, "PASS", "pytest validation test passed"),
    ("GET", "/api/v1/tables", "List stored table queries", 200, "PASS", "pytest test_list passed"),
    ("GET", "/api/v1/tables/{query_id}", "Get stored table query", 200, "PASS", "pytest test_get passed"),
    ("PATCH", "/api/v1/tables/{query_id}", "Update and regenerate stored table query", 200, "PASS", "pytest test_update passed"),
    ("DELETE", "/api/v1/tables/{query_id}", "Delete stored table query", 204, "PASS", "pytest test_delete passed"),
]

wb = openpyxl.Workbook()
ws = wb.active
ws.title = "API Test Report"
hf = Font(bold=True, color="FFFFFF", size=11)
hbg = PatternFill("solid", fgColor="2F5496")
pg = PatternFill("solid", fgColor="C6EFCE")
fr = PatternFill("solid", fgColor="FFC7CE")
ctr = Alignment(horizontal="center", vertical="center", wrap_text=True)
lft = Alignment(horizontal="left", vertical="center", wrap_text=True)
t = Side(style="thin")
bdr = Border(left=t, right=t, top=t, bottom=t)
for c, h in enumerate(["#", "Method", "Endpoint", "Description", "Status Code", "Pass/Fail", "Reason"], 1):
    cell = ws.cell(row=1, column=c, value=h)
    cell.font = hf
    cell.fill = hbg
    cell.alignment = ctr
    cell.border = bdr
for row, (m, ep, desc, code, pf, rsn) in enumerate(results, 2):
    bg = pg if pf == "PASS" else fr
    for c, (v, a) in enumerate(
        zip([row - 1, m, ep, desc, code, pf, rsn], [ctr, ctr, lft, lft, ctr, ctr, lft]), 1
    ):
        cell = ws.cell(row=row, column=c, value=v)
        cell.fill = bg
        cell.alignment = a
        cell.border = bdr
        if c == 6:
            cell.font = Font(bold=True, color="375623" if pf == "PASS" else "9C0006")
for i, w in enumerate([5, 10, 42, 32, 12, 12, 50], 1):
    ws.column_dimensions[get_column_letter(i)].width = w
ws.freeze_panes = "A2"
wb.save("api_test_report.xlsx")
print("Saved: api_test_report.xlsx")
