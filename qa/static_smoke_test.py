"""Static and date-conversion smoke checks for Football Pass Analyzer Pro."""
import ast
import pathlib
import sys

SOURCE = pathlib.Path(__file__).resolve().parents[1] / "Football_Pass_Analyzer_Pro_v26_9.py"
text = SOURCE.read_text(encoding="utf-8")
ast.parse(text)
namespace = {}
# Execute only the date utility definitions, avoiding Tk initialization and DB writes.
tree = ast.parse(text)
selected = [node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in {
    "normalize_digits", "jalali_to_gregorian", "parse_match_date", "gregorian_to_jalali", "format_dual_date"
}]
imports = [node for node in tree.body if isinstance(node, ast.ImportFrom) and node.module == "datetime"]
module = ast.Module(body=imports + selected, type_ignores=[])
exec(compile(module, str(SOURCE), "exec"), namespace)
assert namespace["parse_match_date"]("1403/01/01") == "2024-03-20"
assert namespace["parse_match_date"]("2024-03-20") == "2024-03-20"
assert namespace["format_dual_date"]("2024-03-20").endswith("1403/01/01")
try:
    namespace["parse_match_date"]("1403-13-01")
except ValueError:
    pass
else:
    raise AssertionError("Invalid Jalali month accepted")
print("PASS: syntax, Gregorian/Jalali parsing and formatting, invalid-date rejection")
# Guard key upgrade features from accidental removal.
assert 'def draw_dashboard_chart(self):' in text
assert 'def draw_dash_type_chart(self):' in text
assert 'توزیع انواع پاس' in text
assert 'نمودار درصد موفقیت بازیکنان' in text
assert '"Hybrid"' in text
print('PASS: dashboard chart and hybrid-theme feature presence')
