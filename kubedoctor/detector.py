"""Find unhealthy pods by reading their status."""

# Reasons in state.waiting that mean "something is wrong"
WAITING_PROBLEMS = {
    "CrashLoopBackOff",
    "ImagePullBackOff",
    "ErrImagePull",
    "CreateContainerConfigError",
    "InvalidImageName",
}


def detect(pod: dict) -> list[dict]:
    """Return a list of problems for one pod (empty list = healthy)."""
    namespace = pod["metadata"]["namespace"]
    name = pod["metadata"]["name"]
    status = pod.get("status", {})
    problems = []

    for cs in status.get("containerStatuses") or []:
        waiting = cs.get("state", {}).get("waiting") or {}
        last = cs.get("lastState", {}).get("terminated") or {}
        reason = waiting.get("reason")

        # A container killed for using too much memory
        if last.get("reason") == "OOMKilled":
            reason = "OOMKilled"

        if reason in WAITING_PROBLEMS or reason == "OOMKilled":
            problems.append({
                "namespace": namespace,
                "pod": name,
                "container": cs["name"],
                "reason": "ImagePullBackOff" if reason == "ErrImagePull" else reason,
                "message": waiting.get("message", ""),
                "restarts": cs.get("restartCount", 0),
            })

    # A pod the scheduler cannot place on any node
    if status.get("phase") == "Pending" and not problems:
        for cond in status.get("conditions") or []:
            if cond["type"] == "PodScheduled" and cond["status"] == "False":
                problems.append({
                    "namespace": namespace,
                    "pod": name,
                    "container": None,
                    "reason": "Pending",
                    "message": cond.get("message", ""),
                    "restarts": 0,
                })
    return problems