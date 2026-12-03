"""Format the report and send it (console for now, Telegram next step)."""


def format_report(problem: dict, ctx: dict, diagnosis: dict) -> str:
    where = f"{problem['namespace']}/{problem['pod']}"
    if problem["container"]:
        where += f" (container: {problem['container']})"

    lines = [
        f"🩺 KubeDoctor alert: {problem['reason']}",
        f"Pod: {where}",
        f"Restarts: {problem['restarts']}",
        "",
        f"🔍 Root cause: {diagnosis['root_cause']}",
        f"🛠️ Suggested fix: {diagnosis['fix']}",
    ]
    for hint in diagnosis["hints"]:
        lines.append(f"💡 {hint}")

    if ctx["events"]:
        lines += ["", "📋 Recent events:"]
        lines += [f"  • {e[:200]}" for e in ctx["events"][-3:]]

    if ctx["logs"]:
        lines += ["", "📜 Last logs:"]
        lines += [f"  {l}" for l in ctx["logs"].strip().splitlines()[-5:]]

    return "\n".join(lines)


def notify(text: str) -> None:
    print(text)
    print("-" * 70, flush=True)