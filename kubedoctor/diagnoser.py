"""Turn a problem + its context into a root cause and a suggested fix."""

# General explanation for each kind of failure
RULES = {
    "CrashLoopBackOff": (
        "The container starts, then exits with an error. Kubernetes keeps restarting it.",
        "Read the last logs for the error. Common causes: missing env var or config, "
        "wrong command, or a dependency (database, API) that cannot be reached.",
    ),
    "ImagePullBackOff": (
        "Kubernetes cannot download the container image.",
        "Check that the image name and tag exist in the registry. "
        "For a private registry, add an imagePullSecret.",
    ),
    "OOMKilled": (
        "The container used more memory than its limit and was killed.",
        "Increase resources.limits.memory, or reduce the app's memory usage.",
    ),
    "Pending": (
        "The scheduler cannot place the pod on any node.",
        "Check the requested CPU/memory, nodeSelector, taints and PersistentVolumeClaims.",
    ),
    "CreateContainerConfigError": (
        "The pod uses a Secret or ConfigMap that does not exist.",
        "Create the missing Secret/ConfigMap, or fix its name/key in the pod spec.",
    ),
    "InvalidImageName": (
        "The image name is not valid.",
        "Fix the image field: lowercase, no spaces, format registry/name:tag.",
    ),
}

# Specific clues: if this text appears in the logs/events/message, add this hint
CLUES = [
    ("is not set", "An environment variable is missing. Add it to the pod's env section."),
    ("connection refused", "The app cannot reach a dependency. Check the Service name and port."),
    ("not found: manifest unknown", "This tag does not exist. List the available tags in the registry."),
    ("not found", "Something referenced by the pod does not exist. Check the exact name in the events."),
    ("unauthorized", "The registry refused access. Add or fix the imagePullSecret."),
    ("insufficient cpu", "No node has enough free CPU. Lower resources.requests.cpu or add a node."),
    ("insufficient memory", "No node has enough free memory. Lower resources.requests.memory or add a node."),
    ("untolerated taint", "The nodes are tainted. Add a matching toleration or use another node."),
    ("unbound immediate persistentvolumeclaims", "The PVC is not bound. Check the StorageClass and the PVC."),
]


def diagnose(problem: dict, ctx: dict) -> dict:
    root_cause, fix = RULES.get(problem["reason"], ("Unknown problem.", "Inspect the pod manually."))

    # Search all the text we have for specific clues
    evidence = " ".join([problem["message"], ctx["logs"], *ctx["events"]]).lower()
    hints = []
    for clue, hint in CLUES:
        if clue in evidence and hint not in hints:
            hints.append(hint)

    return {"root_cause": root_cause, "fix": fix, "hints": hints[:3], "engine": "rules"}