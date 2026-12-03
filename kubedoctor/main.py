import time

from kubernetes import client, config

from kubedoctor.collector import collect
from kubedoctor.detector import detect
from kubedoctor.diagnoser import diagnose
from kubedoctor.notifier import format_report, notify

SCAN_INTERVAL_SECONDS = 30


def problem_key(p: dict) -> str:
    """A unique id for a problem, so we report it only once."""
    return f"{p['namespace']}/{p['pod']}/{p['container']}/{p['reason']}"


def scan(v1, seen: set) -> None:
    current = set()
    for pod in v1.list_pod_for_all_namespaces().items:
        pod_dict = v1.api_client.sanitize_for_serialization(pod)
        for p in detect(pod_dict):
            key = problem_key(p)
            current.add(key)
            if key in seen:
                continue  # already reported
            seen.add(key)
            try:
                ctx = collect(v1, p)
                notify(format_report(p, ctx, diagnose(p, ctx)))
            except client.ApiException as e:
                print(f"⚠️ Could not collect context for {key}: {e.reason}")
    # Forget problems that are fixed, so a relapse is reported again
    seen.intersection_update(current)


def main():
    config.load_kube_config()
    v1 = client.CoreV1Api()
    print(f"🩺 KubeDoctor started, scanning every {SCAN_INTERVAL_SECONDS}s (Ctrl+C to stop)\n")
    seen = set()
    while True:
        try:
            scan(v1, seen)
        except Exception as e:
            print(f"⚠️ Scan failed: {e}")
        time.sleep(SCAN_INTERVAL_SECONDS)


if __name__ == "__main__":
    main()