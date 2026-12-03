# 🩺 KubeDoctor

**AI on-call assistant for Kubernetes.** KubeDoctor detects failing workloads, gathers the context an engineer would look at, and suggests the root cause and fix. **Nothing changes in the cluster without human approval.**

> 🚧 Work in progress, built step by step. Follow the roadmap below.

## How it will work

```mermaid
flowchart LR
    A[Failing pod<br/>CrashLoopBackOff · OOMKilled<br/>ImagePullBackOff · Pending] --> B[KubeDoctor<br/>read-only access]
    B --> C[Collect events,<br/>logs & manifest]
    C --> D[Redact secrets]
    D --> E[Diagnosis<br/>root cause + fix]
    E --> F[Telegram alert]
    F --> G{Engineer<br/>approves?}
    G -- yes --> H[Apply fix]
    G -- no --> I[Discard]
```

## Roadmap

- [ ] Local cluster with kind
- [ ] List pods with the Kubernetes Python client
- [ ] Detect CrashLoopBackOff, ImagePullBackOff, OOMKilled, Pending
- [ ] Collect events and logs for a failing pod
- [ ] Redact secrets before anything leaves the cluster (with tests)
- [ ] Rule-based diagnosis and readable report
- [ ] Telegram alerts
- [ ] Docker image + in-cluster deployment with read-only RBAC
- [ ] LLM-powered diagnosis
- [ ] Human approval before applying a fix
- [ ] Helm chart, Terraform, Argo CD
- [ ] Prometheus metrics + Grafana dashboard

## Security by design

- **Read-only RBAC:** KubeDoctor can read pods, logs and events. It cannot change or delete anything, and has no access to Secrets.
- **Secret redaction:** passwords, tokens and keys are masked before any data is sent to an LLM or a chat.
- **Human in the loop:** fixes are only suggested; a person decides.

## Tech stack

`Python` `Kubernetes` `kind` `Docker` `Helm` `Terraform` `Argo CD` `Prometheus` `Grafana` `Telegram API`

## Author

**Maram Rabeh**: [GitHub](https://github.com/MARAM-create)
