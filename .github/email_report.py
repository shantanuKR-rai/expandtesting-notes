"""Build the Notes execution email from Playwright's JSON and HTML reports."""
import json
import os
import re
import shutil
import smtplib
import ssl
from collections import Counter
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from html import escape
from pathlib import Path

IST = timezone(timedelta(hours=5, minutes=30))
COLORS = {"PASS": "#047857", "FAIL": "#b42318", "SKIP": "#995600",
          "FLAKY": "#995600", "REVIEW": "#995600", "ERROR": "#b42318"}
BROWSERS = {"chromium": "Chromium", "firefox": "Firefox", "webkit": "WebKit"}


def specs(suites):
    for suite in suites:
        yield from suite.get("specs", [])
        yield from specs(suite.get("suites", []))


def table(title, headers, rows):
    def row(values, tag, background):
        cells = "".join(
            f'<{tag} style="padding:9px 6px;border-bottom:1px solid #dce4ed;'
            f'color:{COLORS.get(value, "#233957")};overflow-wrap:anywhere">'
            f'{escape(value)}</{tag}>' for value in values
        )
        return f'<tr bgcolor="{background}">{cells}</tr>'

    body = "".join(row(values, "td", "#f5f8fc" if i % 2 else "#ffffff")
                   for i, values in enumerate(rows))
    return (f'<h2 style="font-size:17px;margin:24px 0 8px">{title}</h2>'
            '<table width="100%" style="border-collapse:collapse;font-size:13px;text-align:left">'
            + row(headers, "th", "#e6eef8") + body + "</table>")


def outcome(counts):
    if counts["FAIL"]:
        return "FAIL"
    if counts["FLAKY"] or counts["SKIP"] or not counts:
        return "REVIEW"
    return "PASS"


def build_message(data, env):
    stats = data.get("stats", {})
    start = stats.get("startTime")
    instant = datetime.fromisoformat(start.replace("Z", "+00:00")) if start else datetime.now(IST)
    date = instant.astimezone(IST)
    duration = f"{stats['duration'] / 1000:.1f} seconds" if "duration" in stats else "Unavailable"
    browsers = [p["name"] for p in data.get("config", {}).get("projects", [])]
    counts = Counter()
    by_browser = {}
    cases = []
    issues = []
    for spec in specs(data.get("suites", [])):
        results = {}
        for test in spec["tests"]:
            browser = test["projectName"]
            if browser not in browsers:
                browsers.append(browser)
            status = {"expected": "PASS", "unexpected": "FAIL", "skipped": "SKIP",
                      "flaky": "FLAKY"}[test["status"]]
            results[browser] = status
            counts[status] += 1
            by_browser.setdefault(browser, Counter())[status] += 1
            if status in ("FAIL", "FLAKY"):
                errors = [r["error"] for r in test["results"] if r.get("error")]
                detail = errors[-1].get("message", "") if errors else ""
                detail = re.sub(r"\x1b\[[0-9;]*m", "", detail).strip()
                reason = detail.splitlines()[0][:160] if detail else "See execution logs."
                issues.append(f"{spec['title']} ({browser}, {status}) - {reason}")
        cases.append((spec["title"], results))

    total = sum(counts.values())
    status = outcome(counts)
    if env["RESULT"] != "success" and not counts["FAIL"]:
        status = "ERROR"
        issues.append("The workflow failed outside the recorded test results. Review the run logs.")
    if not total:
        issues.append("No test results were recorded.")
    if counts["SKIP"]:
        issues.append(f"{counts['SKIP']} test executions were skipped.")
    rate = f"{counts['PASS'] / total:.1%}" if total else "N/A"
    trigger = {"schedule": "Scheduled", "workflow_dispatch": "Manual"}.get(
        env["GITHUB_EVENT_NAME"], env["GITHUB_EVENT_NAME"])
    build = "#" + env["GITHUB_RUN_NUMBER"]
    overview = [
        ("Project", "ExpandTesting Notes"), ("Environment", "Practice"),
        ("Framework", "Playwright with TypeScript"),
        ("Execution start" if start else "Report generated", date.strftime("%d %b %Y, %I:%M %p IST")),
        ("Test duration", duration), ("Execution type", trigger), ("Build", build),
        ("Branch", env["GITHUB_REF_NAME"]), ("Overall status", status)
    ]
    summary = [str(total), str(counts["PASS"]), str(counts["FAIL"]),
               str(counts["SKIP"]), str(counts["FLAKY"]), rate]
    sections = table("Execution overview", ["Parameter", "Details"], overview)
    sections += table("Test execution summary",
                      ["Total", "Passed", "Failed", "Skipped", "Flaky", "Pass rate"], [summary])
    if total:
        rows = []
        for browser in browsers:
            group = by_browser.get(browser, Counter())
            rows.append([BROWSERS.get(browser, browser), str(sum(group.values())),
                         str(group["PASS"]), str(group["FAIL"]), outcome(group)])
        sections += table("Cross-browser results", ["Browser", "Total", "Passed", "Failed", "Status"], rows)
        details = []
        for title, results in cases:
            test_id, _, scenario = title.partition(" ")
            details.append([test_id, scenario] + [results.get(b, "-") for b in browsers])
        sections += table("Test case details", ["ID", "Scenario"] +
                          [BROWSERS.get(b, b) for b in browsers], details)

    analysis = issues or ["All test executions passed on the first attempt."]
    links = [("View execution logs", env["RUN_URL"]),
             ("View repository", env["GITHUB_SERVER_URL"] + "/" + env["GITHUB_REPOSITORY"])]
    if env["REPORT_URL"]:
        links.insert(0, ("Download report", env["REPORT_URL"]))
    buttons = "".join(
        f'<a href="{escape(url)}" style="display:inline-block;background:#144c91;color:white;'
        f'padding:10px 14px;border-radius:5px;text-decoration:none;margin:0 6px 6px 0">{label}</a>'
        for label, url in links
    )
    archive = None
    note = "No HTML report was generated. See the execution logs."
    if Path("playwright-report/index.html").is_file():
        archive = Path(shutil.make_archive(f"ExpandTesting_Execution_Report_{date:%Y%m%d}",
                                           "zip", "playwright-report"))
        if archive.stat().st_size <= 17 * 1024 * 1024:
            note = "Extract the attached ZIP and open index.html to review the full report."
        else:
            archive = None
            note = "The ZIP exceeds the email size limit."
    if env["REPORT_URL"]:
        note += " The GitHub download is available for 14 days."

    message = EmailMessage()
    message["From"] = f"QA Automation Team <{env['GMAIL_USERNAME']}>"
    message["To"] = env["REPORT_RECIPIENT"].strip()
    message["Subject"] = f"[{status}] ExpandTesting Notes | Automation Execution Report | {date:%d %b %Y} | {build}"
    message.set_content("\n".join([str(message["Subject"]), *[f"{k}: {v}" for k, v in overview],
                                   f"Passed {counts['PASS']} of {total} ({rate})", *analysis,
                                   *[f"{label}: {url}" for label, url in links], note]))
    intro = {"PASS": "All tests passed.", "FAIL": "One or more tests failed.",
             "REVIEW": "The results need review.", "ERROR": "The workflow encountered an error."}[status]
    findings = "".join(f"<p>{escape(line)}</p>" for line in analysis)
    message.add_alternative(f"""
    <html><body style="background:#eef2f7;margin:0;padding:12px">
    <div style="max-width:680px;margin:auto;background:white;color:#203651;font:14px/1.5 Arial,sans-serif">
      <div style="background:#102b4e;color:white;padding:22px">
        <div style="color:#c3dcfb">ExpandTesting Notes &nbsp;|&nbsp; Quality Engineering</div>
        <h1 style="margin:6px 0;font-size:24px">Automation Execution Report</h1>
        <strong style="display:inline-block;background:{COLORS[status]};padding:4px 14px;border-radius:4px">{status}</strong>
      </div>
      <div style="padding:0 16px 18px">
        <p>Dear Team,</p><p>{intro} The results for {trigger.lower()} run {escape(build)} are below.</p>
        {sections}
        <h2 style="font-size:17px">Failure analysis</h2>{findings}
        <h2 style="font-size:17px">Reports and artifacts</h2>{buttons}
        <p>{escape(note)}</p>
        <p>Regards,<br><b>QA Automation Team</b><br>Quality Engineering | ExpandTesting Notes</p>
      </div>
      <div style="padding:14px;background:#e6eef8;color:#405875;font-size:12px">
        This automated report was generated by GitHub Actions. Please do not reply.
      </div>
    </div></body></html>""", subtype="html", charset="utf-8")
    if archive:
        message.add_attachment(archive.read_bytes(), maintype="application",
                               subtype="zip", filename=archive.name)
    return message


if __name__ == "__main__":
    env = os.environ
    password = env["GMAIL_APP_PASSWORD"].replace(" ", "")
    if not password or not env["GMAIL_USERNAME"] or not env["REPORT_RECIPIENT"].strip():
        raise SystemExit("Configure the Gmail sender, app password and recipient in Actions secrets.")
    try:
        report = json.loads(Path("results.json").read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        report = {}
    email = build_message(report, env)
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ssl.create_default_context(), timeout=30) as smtp:
        smtp.login(env["GMAIL_USERNAME"], password)
        smtp.send_message(email)

