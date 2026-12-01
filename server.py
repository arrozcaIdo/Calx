import html
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs

from calx_lexer import tokenize

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_PATH = os.path.join(BASE_DIR, "index.html")


def badge_class(tok_type: str) -> str:
    if tok_type == "LEXICAL_ERROR":
        return "bg-rose-950/90 text-rose-300 border border-rose-700/70"
    if tok_type.startswith("KW_") or tok_type == "NOISE_WORD":
        return "bg-purple-950/80 text-purple-300 border border-purple-700/60"
    if tok_type in ("TYPE_SPEC", "DIM_CLASS", "STATE_FLAG"):
        return "bg-sky-950/80 text-sky-300 border border-sky-700/60"
    if tok_type in ("UNIT", "DURATION"):
        return "bg-yellow-400/10 text-yellow-300 border border-yellow-400/35"
    if tok_type.startswith(("STRING_", "FSTRING_")) or tok_type in ("NEWLINE", "TAB"):
        return "bg-emerald-950/80 text-emerald-300 border border-emerald-700/60"
    if tok_type in ("MATRIX_LIT", "FLOAT_LIT", "INT_LIT", "BOOL_LIT", "NULL_LIT"):
        return "bg-indigo-950/80 text-indigo-300 border border-indigo-700/60"
    if tok_type == "IDENTIFIER":
        return "bg-slate-900 text-sky-300 border border-sky-500/40"
    return "bg-slate-900/90 text-slate-300 border border-calx-border"


def build_output_html(code: str) -> tuple[str, int]:
    if not code.strip():
        empty_html = """
        <div class="h-full flex flex-col items-center justify-center text-center text-slate-500 p-6 select-none">
          <p class="text-xs font-semibold text-yellow-400/90">calx&gt; Ready for lexical analysis</p>
          <p class="text-[11px] text-slate-500 mt-1 max-w-sm">
            Enter your Calx statements on the left and click <span class="text-yellow-300">Tokenize</span>.
          </p>
        </div>
        """
        return empty_html, 0

    tokens = tokenize(code)
    error_count = sum(1 for t, _ in tokens if t == "LEXICAL_ERROR")
    valid_count = len(tokens) - error_count

    rows = []
    for tok_type, tok_val in tokens:
        is_err = tok_type == "LEXICAL_ERROR"
        val_color = "text-rose-300" if is_err else "text-yellow-300"
        rows.append(
            f"""
            <tr class="hover:bg-slate-900/50 transition">
              <td class="py-2 px-3 w-48 align-top">
                <span class="inline-block px-2.5 py-0.5 rounded text-[11px] font-semibold tracking-wide {badge_class(tok_type)}">
                  {html.escape(tok_type)}
                </span>
              </td>
              <td class="py-2 px-3 font-medium break-all {val_color}">
                {html.escape(tok_val)}
              </td>
            </tr>
            """
        )

    dot_color = "bg-rose-400" if error_count > 0 else "bg-yellow-400"
    table_html = f"""
    <div class="rounded-lg border border-calx-border bg-calx-bg/80 overflow-hidden shadow-inner">
      <table class="w-full text-left text-xs border-collapse">
        <thead>
          <tr class="bg-calx-header/90 text-slate-400 border-b border-calx-border text-[11px] uppercase tracking-wider">
            <th class="py-2 px-3 w-48">Token Category</th>
            <th class="py-2 px-3">Raw Value / Lexeme</th>
          </tr>
        </thead>
<tbody class="divide-y divide-[#1b2847]">
          {''.join(rows)}
        </tbody>
      </table>
      <div class="bg-calx-header/70 px-3 py-2 text-[11px] text-slate-400 border-t border-calx-border flex items-center justify-between">
        <span>Successfully scanned: <strong class="text-yellow-400">{valid_count}</strong> valid token(s)</span>
        <span class="w-2 h-2 rounded-full {dot_color}"></span>
      </div>
    </div>
    """
    return table_html, len(tokens)


class CalxHandler(BaseHTTPRequestHandler):
    def render_page(self, code: str = ""):
        with open(TEMPLATE_PATH, "r", encoding="utf-8") as f:
            page = f.read()

        output_html, token_count = build_output_html(code)
        page = page.replace("{{CODE_VALUE}}", html.escape(code))
        page = page.replace("{{TOKEN_COUNT}}", str(token_count))
        page = page.replace("{{OUTPUT_HTML}}", output_html)

        body = page.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        self.render_page("")

    def do_POST(self):
        content_length = int(self.headers.get("Content-Length", 0))
        raw_body = self.rfile.read(content_length).decode("utf-8")
        form_data = parse_qs(raw_body, keep_blank_values=True)
        code = form_data.get("code", [""])[0]
        self.render_page(code)


if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 8000), CalxHandler)
    print("========================================")
    print(" Calx Lexical Analyzer Terminal")
    print(" Running at: http://localhost:8000")
    print("========================================")
    server.serve_forever()