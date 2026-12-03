from kubernetes import client, config


def main():
    # 1. Load the connection settings kubectl uses (~/.kube/config)
    config.load_kube_config()

    # 2. Create a client for the "core" Kubernetes API (pods, services, events...)
    v1 = client.CoreV1Api()

    # 3. Ask the API server for every pod in every namespace
    pods = v1.list_pod_for_all_namespaces().items
    print(f"Found {len(pods)} pods\n")

    # 4. Print one line per pod
    for pod in pods:
        print(f"{pod.metadata.namespace:<20} {pod.metadata.name:<50} {pod.status.phase}")


if __name__ == "__main__":
    main()