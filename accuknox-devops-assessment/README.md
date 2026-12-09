# Accuknox DevOps Trainee Practical Assessment

Complete implementation for **Problem Statement 1 (Wisecow on Kubernetes with TLS & CI/CD)** and **Problem Statement 2 (System Health Monitor & Application Health Checker)**.

---

## Repository Structure

```text
.
├── .github/workflows/ci-cd.yml       # GitHub Actions CI/CD (Build, Push & K8s Deploy)
├── k8s/
│   ├── deployment.yaml               # Wisecow Kubernetes Deployment
│   ├── service.yaml                  # ClusterIP Service exposing port 80 -> 4499
│   └── ingress-tls.yaml              # NGINX Ingress with TLS termination
├── scripts/
│   ├── generate-tls-cert.sh          # Self-signed TLS cert & K8s secret generator
│   ├── system_health_monitor.py      # Problem 2 (Obj 1): Linux System Health Monitor
│   └── app_health_checker.py         # Problem 2 (Obj 4): HTTP/HTTPS App Health Checker
├── Dockerfile                        # Container image definition for Wisecow
└── wisecow.sh                        # Wisecow application script
```

---

## Problem Statement 1: Wisecow on Kubernetes

### 1. Build & Run Locally with Docker
```bash
docker build -t wisecow:local .
docker run -d -p 4499:4499 --name wisecow wisecow:local
curl http://localhost:4499
```

### 2. Deploy to Kubernetes with TLS
Ensure an NGINX Ingress Controller is installed in your cluster (`minikube addons enable ingress` for Minikube).

```bash
# 1. Create TLS Secret for wisecow.local
chmod +x scripts/generate-tls-cert.sh
./scripts/generate-tls-cert.sh wisecow.local default

# 2. Update image in k8s/deployment.yaml (or let GitHub Actions inject it)
# 3. Apply manifests
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl apply -f k8s/ingress-tls.yaml
```

Add `<INGRESS_IP> wisecow.local` to `/etc/hosts`, then test:
```bash
curl -k https://wisecow.local
```

### 3. Configure GitHub Actions CI/CD
Set the following repository secrets in **Settings -> Secrets and variables -> Actions**:
- `DOCKER_USERNAME`: Your Docker Hub username
- `DOCKER_PASSWORD`: Your Docker Hub access token
- `KUBE_CONFIG`: Base64-encoded kubeconfig (`cat ~/.kube/config | base64 -w 0`)

---

## Problem Statement 2: Automation Scripts (Python)

Both scripts use only the Python 3 standard library (no `pip install` required).

### 1. System Health Monitoring (`scripts/system_health_monitor.py`)
Checks CPU, memory, disk space, and running processes against thresholds (default: 80% / 300 processes), printing and logging alerts to `system_health.log`.
```bash
python3 scripts/system_health_monitor.py
python3 scripts/system_health_monitor.py --cpu-threshold 75 --mem-threshold 85
```

### 2. Application Health Checker (`scripts/app_health_checker.py`)
Checks an HTTP/HTTPS endpoint and reports `UP` or `DOWN` based on HTTP status codes and connectivity.
```bash
python3 scripts/app_health_checker.py https://wisecow.local --insecure
python3 scripts/app_health_checker.py http://localhost:4499
```
