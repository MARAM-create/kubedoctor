from kubedoctor.diagnoser import diagnose


def make(reason, message="", logs="", events=None):
    problem = {"reason": reason, "message": message}
    ctx = {"logs": logs, "events": events or []}
    return diagnose(problem, ctx)


def test_crashloop_with_missing_env_var():
    d = make("CrashLoopBackOff", logs="ERROR: DATABASE_URL is not set")
    assert "restarting" in d["root_cause"]
    assert any("environment variable" in h for h in d["hints"])


def test_pending_insufficient_cpu():
    d = make("Pending", message="0/1 nodes are available: 1 Insufficient cpu.")
    assert any("CPU" in h for h in d["hints"])


def test_unknown_reason_does_not_crash():
    d = make("SomethingNew")
    assert d["root_cause"] == "Unknown problem."