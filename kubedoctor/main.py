from kubernetes import client, config

from kubedoctor.detector import detect


def main():
    config.load_kube_config()
    v1 = client.CoreV1Api()
    pods = v1.list_pod_for_all_namespaces().items

    found = 0
    for pod in pods:
        pod_dict = v1.api_client.sanitize_for_serialization(pod)
        for p in detect(pod_dict):
            found += 1
            print(f"🚨 {p['reason']:<28} {p['namespace']}/{p['pod']}  (restarts: {p['restarts']})")
            if p["message"]:
                print(f"   {p['message'][:150]}")

    print(f"\n{len(pods)} pods scanned, {found} problems found")


if __name__ == "__main__":
    main()