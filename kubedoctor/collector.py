"""Collect the context an engineer would look at: events, logs and manifest."""
import yaml
from kubernetes import client
from kubedoctor.redactor import redact

MAX_LOG_LINES = 30

# For these reasons the container never started, so there are no logs
NO_LOGS = {"ImagePullBackOff", "Pending", "CreateContainerConfigError", "InvalidImageName"}


def get_events(v1, namespace: str, pod_name: str) -> list[str]:
    """Last events about this pod (like kubectl get events)."""
    events = v1.list_namespaced_event(
        namespace, field_selector=f"involvedObject.name={pod_name}"
    ).items
    events = [v1.api_client.sanitize_for_serialization(e) for e in events]
    # Sort by time, oldest first
    events.sort(key=lambda e: e.get("lastTimestamp") or e.get("eventTime") or "")
    return [f"{e['type']} {e['reason']}: {e['message']}" for e in events[-5:]]


def get_logs(v1, problem: dict) -> str:
    """Last log lines of the container (like kubectl logs --previous)."""
    if problem["reason"] in NO_LOGS or not problem["container"]:
        return ""
    # A crashed container: the error is in the PREVIOUS run, so try that first
    for previous in (True, False):
        try:
            return v1.read_namespaced_pod_log(
                problem["pod"], problem["namespace"],
                container=problem["container"],
                previous=previous, tail_lines=MAX_LOG_LINES,
            )
        except client.ApiException:
            continue
    return ""


def get_manifest(v1, namespace: str, pod_name: str) -> str:
    """The pod's configuration (like kubectl get pod -o yaml), without noise."""
    pod = v1.read_namespaced_pod(pod_name, namespace)
    pod = v1.api_client.sanitize_for_serialization(pod)
    pod.pop("status", None)                         # already used by the detector
    pod["metadata"].pop("managedFields", None)      # internal bookkeeping, not useful
    return yaml.safe_dump(pod["spec"], sort_keys=False)


def collect(v1, problem: dict) -> dict:
    """Gather everything about one problem, with secrets removed."""
    return {
        "events": [redact(e) for e in get_events(v1, problem["namespace"], problem["pod"])],
        "logs": redact(get_logs(v1, problem)),
        "manifest": redact(get_manifest(v1, problem["namespace"], problem["pod"])),
    }