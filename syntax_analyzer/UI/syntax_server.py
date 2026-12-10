import html
import os
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs

# Allow running directly from syntax_analyzer/UI/
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from syntax_analyzer.calx_parser import CalxParser
from syntax_analyzer.diagnostics import build_diagnostic, format_diagnostic
from syntax_analyzer.domain_blocks import (
    read_reaction,
    read_task,
    read_theory,
    summarize,
)
from syntax_analyzer.semantics import SemanticAnalyzer

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_PATH = os.path.join(BASE_DIR, "syntax_index.html")
STYLE_PATH = os.path.join(BASE_DIR, "syntax_style.css")

PARSER = CalxParser()


def action_badge_class(action: str) -> str:
    if action == "ACCEPT":
        return "bg-emerald-950/90 text-emerald-300 border border-emerald-700/70"
    if action == "REJECT":
        return "bg-rose-950/90 text-rose-300 border border-rose-700/70"
    if action == "MATCH":
        return "bg-yellow-400/10 text-yellow-300 border border-yellow-400/35"
    if action == "EXPAND":
        return "bg-sky-950/80 text-sky-300 border border-sky-700/60"
    if action == "EPSILON":
        return "bg-purple-950/80 text-purple-300 border border-purple-700/60"
    return "bg-slate-900/90 text-slate-300 border border-calx-border"


def render_tree_html(node) -> str:
    if node.token is not None:
        lex = html.escape(repr(node.token.lexeme))
        sym = html.escape(node.symbol)
        pos = f"L{node.token.line}:C{node.token.column}"
        return (
            f'<div class="py-0.5 flex items-baseline gap-2">'
            f'<span class="text-sky-300 font-semibold">{sym}</span>'
            f'<span class="text-yellow-300">{lex}</span>'
            f'<span class="text-[10px] text-slate-500">{pos}</span>'
            f"</div>"
        )

    children_html = "".join(render_tree_html(child) for child in node.children)
    sym = html.escape(node.symbol)
    if not children_html:
        return (
            f'<div class="py-0.5 flex items-baseline gap-2">'
            f'<span class="text-purple-300">{sym}</span>'
            f'<span class="text-slate-500 text-[11px]">ε</span>'
            f"</div>"
        )

    return (
        f'<div class="py-0.5">'
        f'<div class="text-slate-200 font-semibold">{sym}</div>'
        f'<div class="tree-branch">{children_html}</div>'
        f"</div>"
    )


def render_summary_html(tree) -> str:
    lines = summarize(tree)
    stmt_items = "".join(
        f'<li class="py-1.5 px-3 flex items-center justify-between hover:bg-slate-900/50">'
        f'<span class="text-slate-200">{html.escape(line)}</span>'
        f'<span class="text-[10px] px-2 py-0.5 rounded bg-sky-950/80 text-sky-300 border border-sky-700/60">stmt</span>'
        f"</li>"
        for line in lines
    )

    blocks_html = []

    for node in tree.find_all("reaction_block"):
        data = read_reaction(node)
        reactants = " + ".join(f"{c} {name}" for c, name in data["reactants"])
        products = " + ".join(f"{c} {name}" for c, name in data["products"])
        blocks_html.append(
            f'<div class="rounded-lg border border-calx-border bg-calx-bg/80 p-3 space-y-1">'
            f'<div class="flex items-center gap-2">'
            f'<span class="px-2 py-0.5 rounded text-[10px] font-semibold bg-purple-950/80 text-purple-300 border border-purple-700/60">REACTION</span>'
            f'<span class="text-yellow-300 font-semibold">{html.escape(data["name"])}</span>'
            f"</div>"
            f'<div class="text-slate-300 text-xs">{html.escape(reactants)} <span class="text-sky-400">{html.escape(data["arrow"])}</span> {html.escape(products)}</div>'
            f"</div>"
        )

    for node in tree.find_all("theory_block"):
        data = read_theory(node)
        dirs = ", ".join(f"{k}={v}" for k, v in data["directives"].items())
        blocks_html.append(
            f'<div class="rounded-lg border border-calx-border bg-calx-bg/80 p-3 space-y-1">'
            f'<div class="flex items-center gap-2">'
            f'<span class="px-2 py-0.5 rounded text-[10px] font-semibold bg-sky-950/80 text-sky-300 border border-sky-700/60">THEORY</span>'
            f'<span class="text-yellow-300 font-semibold">{html.escape(data["name"])}</span>'
            f"</div>"
            f'<div class="text-slate-300 text-xs">{html.escape(dirs)}</div>'
            f"</div>"
        )

    for node in tree.find_all("task_block"):
        data = read_task(node)
        dirs = ", ".join(f"{k}={v}" for k, v in data["directives"].items())
        hooks = ", ".join(h[0] for h in data["hooks"]) or "none"
        blocks_html.append(
            f'<div class="rounded-lg border border-calx-border bg-calx-bg/80 p-3 space-y-1">'
            f'<div class="flex items-center gap-2">'
            f'<span class="px-2 py-0.5 rounded text-[10px] font-semibold bg-yellow-400/10 text-yellow-300 border border-yellow-400/35">TASK</span>'
            f'<span class="text-yellow-300 font-semibold">{html.escape(data["name"])}</span>'
            f"</div>"
            f'<div class="text-slate-300 text-xs">{html.escape(dirs)}</div>'
            f'<div class="text-slate-500 text-[11px]">Hooks: {html.escape(hooks)}</div>'
            f"</div>"
        )

    domain_section = (
        f'<div class="space-y-2 mt-3"><div class="text-[11px] uppercase tracking-wider text-slate-400">Extracted Domain Blocks</div>{"".join(blocks_html)}</div>'
        if blocks_html
        else ""
    )

    return f"""
    <div class="rounded-lg border border-calx-border bg-calx-bg/80 overflow-hidden shadow-inner">
      <div class="bg-calx-header/90 px-3 py-2 text-[11px] uppercase tracking-wider text-slate-400 border-b border-calx-border">
        Recognized Statements ({len(lines)})
      </div>
      <ul class="divide-y divide-[#1b2847] text-xs">{stmt_items}</ul>
    </div>
    {domain_section}
    """


def render_semantics_html(report) -> str:
    sections = []

    if report["errors"]:
        err_items = "".join(
            f'<li class="p-3 space-y-0.5">'
            f'<div class="flex items-center justify-between">'
            f'<span class="font-bold text-rose-300">{html.escape(err_type)}</span>'
            f'<span class="text-[10px] text-rose-400/80">{f"Line {line}" if line else ""}</span>'
            f"</div>"
            f'<div class="text-rose-200 text-xs">{html.escape(msg)}</div>'
            f"</li>"
            for err_type, msg, line in report["errors"]
        )
        sections.append(
            f'<div class="rounded-lg border border-rose-700/70 bg-rose-950/50 overflow-hidden shadow-md">'
            f'<div class="bg-rose-950/90 px-3 py-2 text-[11px] uppercase tracking-wider text-rose-300 font-semibold border-b border-rose-800/70">Semantic Errors ({len(report["errors"])})</div>'
            f'<ul class="divide-y divide-rose-900/60">{err_items}</ul>'
            f"</div>"
        )

    if report["checks"]:
        check_rows = "".join(
            f'<tr class="hover:bg-slate-900/50 transition">'
            f'<td class="py-2 px-3 w-28"><span class="px-2 py-0.5 rounded text-[10px] font-semibold bg-slate-900 text-sky-300 border border-sky-500/40">{html.escape(cat)}</span></td>'
            f'<td class="py-2 px-3 text-yellow-300 font-semibold">{html.escape(name)}</td>'
            f'<td class="py-2 px-3 w-20"><span class="px-2 py-0.5 rounded text-[10px] font-semibold {"bg-emerald-950/90 text-emerald-300 border border-emerald-700/70" if ok else "bg-rose-950/90 text-rose-300 border border-rose-700/70"}">{"PASS" if ok else "FAIL"}</span></td>'
            f'<td class="py-2 px-3 text-slate-300">{html.escape(detail)}</td>'
            f"</tr>"
            for cat, name, ok, detail in report["checks"]
        )
        sections.append(
            f'<div class="rounded-lg border border-calx-border bg-calx-bg/80 overflow-hidden shadow-inner">'
            f'<div class="bg-calx-header/90 px-3 py-2 text-[11px] uppercase tracking-wider text-slate-400 border-b border-calx-border">Domain &amp; Chemical Validations</div>'
            f'<table class="w-full text-left text-xs border-collapse"><tbody class="divide-y divide-[#1b2847]">{check_rows}</tbody></table>'
            f"</div>"
        )

    if report["symbols"]:
        sym_rows = "".join(
            f'<tr class="hover:bg-slate-900/50 transition">'
            f'<td class="py-1.5 px-3 text-yellow-300 font-semibold">{html.escape(name)}</td>'
            f'<td class="py-1.5 px-3 text-sky-300">{html.escape(ctype.base)}</td>'
            f"</tr>"
            for name, (ctype, _) in report["symbols"].items()
        )
        sections.append(
            f'<div class="rounded-lg border border-calx-border bg-calx-bg/80 overflow-hidden shadow-inner">'
            f'<div class="bg-calx-header/90 px-3 py-2 text-[11px] uppercase tracking-wider text-slate-400 border-b border-calx-border">Symbol Table ({len(report["symbols"])})</div>'
            f'<table class="w-full text-left text-xs border-collapse">'
            f'<thead><tr class="bg-calx-header/60 text-slate-500 border-b border-calx-border text-[10px] uppercase">'
            f'<th class="py-1.5 px-3">Identifier</th><th class="py-1.5 px-3">Base Type</th></tr></thead>'
            f'<tbody class="divide-y divide-[#1b2847]">{sym_rows}</tbody></table>'
            f"</div>"
        )

    if not sections:
        return '<div class="rounded-lg border border-calx-border bg-calx-bg/80 p-4 text-xs text-slate-400">No declarations or domain blocks to validate.</div>'

    return f'<div class="space-y-3">{"".join(sections)}</div>'


def render_trace_html(trace) -> str:
    rows = []
    for entry in trace:
        top = entry.stack[-1] if entry.stack else ""
        if entry.production is not None:
            rhs = " ".join(entry.production) if entry.production else "ε"
            rule_text = f"{top} → {rhs}"
        else:
            rule_text = "—"

        rows.append(
            f"""
            <tr class="hover:bg-slate-900/50 transition">
              <td class="py-1.5 px-3 text-slate-500 w-14">{entry.step:03}</td>
              <td class="py-1.5 px-3 w-28">
                <span class="inline-block px-2 py-0.5 rounded text-[10px] font-semibold tracking-wide {action_badge_class(entry.action)}">
                  {html.escape(entry.action)}
                </span>
              </td>
              <td class="py-1.5 px-3 text-sky-300">{html.escape(top)}</td>
              <td class="py-1.5 px-3 text-yellow-300">{html.escape(entry.lookahead)}</td>
              <td class="py-1.5 px-3 text-slate-300 break-all">{html.escape(rule_text)}</td>
            </tr>
            """
        )

    return f"""
    <div class="rounded-lg border border-calx-border bg-calx-bg/80 overflow-hidden shadow-inner">
      <table class="w-full text-left text-xs border-collapse">
        <thead>
          <tr class="bg-calx-header/90 text-slate-400 border-b border-calx-border text-[11px] uppercase tracking-wider">
            <th class="py-2 px-3 w-14">#</th>
            <th class="py-2 px-3 w-28">Action</th>
            <th class="py-2 px-3">Stack Top</th>
            <th class="py-2 px-3">Lookahead</th>
            <th class="py-2 px-3">Production</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-[#1b2847]">
          {"".join(rows)}
        </tbody>
      </table>
    </div>
    """


def build_output_html(code: str, include_trace: bool = False) -> tuple[str, str, int, int, str]:
    if not code.strip():
        empty_html = """
        <div class="h-full flex flex-col items-center justify-center text-center text-slate-500 p-6 select-none">
          <p class="text-xs font-semibold text-yellow-400/90">calx&gt; Ready for syntax &amp; semantic analysis</p>
          <p class="text-[11px] text-slate-500 mt-1 max-w-sm">
            Enter your Calx program on the left and click <span class="text-yellow-300">Parse</span>.
          </p>
        </div>
        """
        idle_badge = '<span class="px-2 py-0.5 rounded bg-slate-900 text-slate-400 border border-calx-border text-[10px]">IDLE</span>'
        return empty_html, idle_badge, 0, 0, "Trace: off"

    result = PARSER.parse_source(code, trace=include_trace)
    step_count = len(result.trace)
    step_meta = f"PDA Steps: {step_count}" if include_trace else "Trace: off"

    if result.accepted and result.tree is not None:
        sem = SemanticAnalyzer()
        sem_report = sem.analyze_tree(result.tree)

        if sem_report["ok"]:
            status_badge = '<span class="px-2 py-0.5 rounded bg-emerald-950/90 text-emerald-300 border border-emerald-700/70 text-[10px] font-semibold">ACCEPTED</span>'
            banner_html = """
            <div class="rounded-lg border border-emerald-700/60 bg-emerald-950/40 px-3.5 py-2.5 flex items-center justify-between text-xs">
              <span class="text-emerald-300 font-semibold">Syntax &amp; Semantics Accepted — No </span>
              <span class="w-2 h-2 rounded-full bg-emerald-400"></span>
            </div>
            """
            tree_checked, sem_checked = "checked", ""
        else:
            status_badge = '<span class="px-2 py-0.5 rounded bg-amber-950/90 text-amber-300 border border-amber-700/70 text-[10px] font-semibold">SEMANTIC ERROR</span>'
            banner_html = f"""
            <div class="rounded-lg border border-rose-700/70 bg-rose-950/40 px-3.5 py-2.5 flex items-center justify-between text-xs">
              <span class="text-rose-300 font-semibold">Syntax Accepted · {len(sem_report["errors"])} Semantic Error(s) Found</span>
              <span class="w-2 h-2 rounded-full bg-rose-400"></span>
            </div>
            """
            tree_checked, sem_checked = "", "checked"

        tree_html = render_tree_html(result.tree)
        summary_html = render_summary_html(result.tree)
        semantics_html = render_semantics_html(sem_report)

        trace_radio = '<input type="radio" name="output-tab" id="tab-trace" class="tab-radio">' if include_trace else ""
        trace_label = (
            f'<label for="tab-trace" class="px-3 py-1.5 rounded-lg bg-slate-900/90 text-slate-300 border border-calx-border cursor-pointer transition">PDA Trace ({step_count})</label>'
            if include_trace
            else ""
        )
        trace_panel = (
            f'<div id="panel-trace" class="tab-panel">{render_trace_html(result.trace)}</div>'
            if include_trace
            else ""
        )

        output_html = f"""
        <div class="space-y-3">
          {banner_html}

          <input type="radio" name="output-tab" id="tab-tree" class="tab-radio" {tree_checked}>
          <input type="radio" name="output-tab" id="tab-summary" class="tab-radio">
          <input type="radio" name="output-tab" id="tab-semantics" class="tab-radio" {sem_checked}>
          {trace_radio}

          <div class="tab-bar flex items-center gap-2 text-[11px] select-none flex-wrap">
            <label for="tab-tree" class="px-3 py-1.5 rounded-lg bg-slate-900/90 text-slate-300 border border-calx-border cursor-pointer transition">Parse Tree</label>
            <label for="tab-summary" class="px-3 py-1.5 rounded-lg bg-slate-900/90 text-slate-300 border border-calx-border cursor-pointer transition">Statements &amp; Blocks</label>
            <label for="tab-semantics" class="px-3 py-1.5 rounded-lg bg-slate-900/90 text-slate-300 border border-calx-border cursor-pointer transition">Semantics</label>
            {trace_label}
          </div>

          <div class="tab-content">
            <div id="panel-tree" class="tab-panel rounded-lg border border-calx-border bg-calx-bg/80 p-3.5 text-xs overflow-x-auto shadow-inner">
              {tree_html}
            </div>
            <div id="panel-summary" class="tab-panel">
              {summary_html}
            </div>
            <div id="panel-semantics" class="tab-panel">
              {semantics_html}
            </div>
            {trace_panel}
          </div>
        </div>
        """
        return output_html, status_badge, result.consumed, step_count, step_meta

    # Rejected / Diagnostic view
    status_badge = '<span class="px-2 py-0.5 rounded bg-rose-950/90 text-rose-300 border border-rose-700/70 text-[10px] font-semibold">REJECTED</span>'
    diag = result.diagnostic or build_diagnostic(result.error, code)
    formatted_diag = format_diagnostic(diag, debug=include_trace)
    trace_section = (
        f'<div class="space-y-2"><div class="text-[11px] uppercase tracking-wider text-slate-400">PDA Execution Trace up to Rejection</div>{render_trace_html(result.trace)}</div>'
        if include_trace and result.trace
        else ""
    )

    output_html = f"""
    <div class="space-y-3">
      <div class="rounded-lg border border-rose-700/70 bg-rose-950/50 overflow-hidden shadow-md">
        <div class="bg-rose-950/90 px-3.5 py-2 border-b border-rose-800/70 flex items-center justify-between text-xs">
          <span class="font-bold text-rose-300">SyntaxError · {html.escape(diag.code)}</span>
          <span class="w-2 h-2 rounded-full bg-rose-400"></span>
        </div>
        <pre class="p-3.5 text-xs text-rose-200 whitespace-pre-wrap overflow-x-auto leading-relaxed">{html.escape(formatted_diag)}</pre>
      </div>
      {trace_section}
    </div>
    """
    return output_html, status_badge, result.consumed, step_count, step_meta


class CalxSyntaxHandler(BaseHTTPRequestHandler):
    def render_page(self, code: str = "", include_trace: bool = False):
        with open(TEMPLATE_PATH, "r", encoding="utf-8") as f:
            page = f.read()

        output_html, status_badge, consumed, step_count, step_meta = build_output_html(
            code, include_trace
        )
        page = page.replace("{{CODE_VALUE}}", html.escape(code))
        page = page.replace("{{TRACE_CHECKED}}", "checked" if include_trace else "")
        page = page.replace("{{STATUS_BADGE}}", status_badge)
        page = page.replace("{{CONSUMED_COUNT}}", str(consumed))
        page = page.replace("{{STEP_COUNT}}", str(step_count))
        page = page.replace("{{STEP_META}}", step_meta)
        page = page.replace("{{OUTPUT_HTML}}", output_html)

        body = page.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/syntax_style.css":
            with open(STYLE_PATH, "rb") as f:
                css = f.read()
            self.send_response(200)
            self.send_header("Content-Type", "text/css; charset=utf-8")
            self.send_header("Content-Length", str(len(css)))
            self.end_headers()
            self.wfile.write(css)
            return

        self.render_page("", include_trace=False)

    def do_POST(self):
        content_length = int(self.headers.get("Content-Length", 0))
        raw_body = self.rfile.read(content_length).decode("utf-8")
        form_data = parse_qs(raw_body, keep_blank_values=True)
        code = form_data.get("code", [""])[0]
        include_trace = "trace" in form_data
        self.render_page(code, include_trace=include_trace)


if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 8001), CalxSyntaxHandler)
    print("========================================")
    print(" Calx Syntax Analyzer Terminal")
    print(" Running at: http://localhost:8001")
    print("========================================")
    server.serve_forever()