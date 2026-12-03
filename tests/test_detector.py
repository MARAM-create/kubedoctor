from kubedoctor.detector import detect


def make_pod(container_status=None, phase="Running", conditions=None):
    """Build a fake pod dict, shaped like kubectl get pod -o json."""
    return {
        "metadata": {"name": "web-1", "namespace": "demo"},
        "status": {
            "phase": phase,
            "containerStatuses": [container_status] if container_status else [],
            "conditions": conditions or [],
        },
    }


def test_healthy_pod_has_no_problem():
    cs = {"name": "app", "restartCount": 0, "state": {"running": {}}}
    assert detect(make_pod(cs)) == []


def test_crashloop():
    cs = {"name": "app", "restartCount": 5,
          "state": {"waiting": {"reason": "CrashLoopBackOff"}}}
    [problem] = detect(make_pod(cs))
    assert problem["reason"] == "CrashLoopBackOff"
    assert problem["restarts"] == 5


def test_oom_is_detected_from_last_state():
    cs = {"name": "app", "restartCount": 3,
          "state": {"waiting": {"reason": "CrashLoopBackOff"}},
          "lastState": {"terminated": {"reason": "OOMKilled"}}}
    [problem] = detect(make_pod(cs))
    assert problem["reason"] == "OOMKilled"


def test_err_image_pull_becomes_image_pull_backoff():
    cs = {"name": "app", "state": {"waiting": {"reason": "ErrImagePull"}}}
    [problem] = detect(make_pod(cs))
    assert problem["reason"] == "ImagePullBackOff"


def test_pending_pod():
    cond = [{"type": "PodScheduled", "status": "False",
             "message": "0/1 nodes are available: 1 Insufficient cpu."}]
    [problem] = detect(make_pod(phase="Pending", conditions=cond))
    assert problem["reason"] == "Pending"
    assert "Insufficient cpu" in problem["message"]


def test_container_creating_is_not_a_problem():
    cs = {"name": "app", "state": {"waiting": {"reason": "ContainerCreating"}}}
    assert detect(make_pod(cs, phase="Pending")) == []