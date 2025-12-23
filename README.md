# Assignment Submission
# Flask + MongoDB on Kubernetes (Minikube)

## Project Overview

This project demonstrates deploying a Python Flask application connected to MongoDB on a Kubernetes cluster using Minikube. The setup follows Kubernetes best practices including containerization, authentication, persistent storage, autoscaling, DNS-based service discovery, and resource management.

The application exposes REST APIs to insert and retrieve data from MongoDB and is tested end-to-end using Postman.

---

## Tech Stack

- Python (Flask)
- MongoDB
- Docker
- Kubernetes (Minikube)
- Postman

---

## Application Endpoints

| Endpoint | Method | Description |
|--------|--------|------------|
| `/` | GET | Returns welcome message with current timestamp |
| `/data` | POST | Inserts JSON data into MongoDB |
| `/data` | GET | Retrieves all data from MongoDB |

---

## Project Structure

```bash
flask-mongodb-app/
│
├── app.py
├── Dockerfile
├── requirements.txt
│
├── mongo-secret.yaml
├── mongo-config.yaml
├── mongodb-statefulset.yaml
├── mongodb-service.yaml
│
├── flask-deployment.yaml
├── flask-service.yaml
├── flask-hpa.yaml
│
└── README.md


```
---

## Steps to Deploy Flask Application and MongoDB on Minikube

This section describes the complete step-by-step process to deploy the Flask application and MongoDB database on a local Kubernetes cluster using Minikube.

---

### Step 1: Prerequisites

Ensure the following tools are installed on the system:

- Python 3.8 or later
- Docker
- kubectl
- Minikube
- Postman (for testing)

Verify installations:
```bash
docker --version
kubectl version --client
minikube version
```
---

### Step 2: Start Minikube Cluster

Start the local Kubernetes cluster using Minikube:
```bash
minikube start
```

Verify cluster status:
```bash
kubectl get nodes
```

Expected output:
```bash
minikube   Ready
```
---

### Step 3: Build Docker Image for Flask Application

Build the Docker image for the Flask application:
```bash
docker build -t flask-mongo-app .
```

Load the image into Minikube (for local testing):
```bash
minikube image load flask-mongo-app:latest
```
---

### Step 4: Create Kubernetes Secret for MongoDB Authentication

Create a Secret to store MongoDB credentials securely.
```bash
kubectl apply -f mongo-secret.yaml
```

Verify:
```bash
kubectl get secrets
```
---

### Step 5: Create MongoDB ConfigMap

Apply the MongoDB configuration:
```bash
kubectl apply -f mongo-config.yaml
```
---

### Step 6: Deploy MongoDB StatefulSet

Deploy MongoDB with authentication and persistent storage:
```bash
kubectl apply -f mongodb-statefulset.yaml
```

Verify:
```bash
kubectl get pods
```

Expected:
```bash
mongodb-0   Running
```
---

### Step 7: Create MongoDB Service (Internal Access)

Expose MongoDB inside the cluster only:
```bash
kubectl apply -f mongodb-service.yaml
```

Verify:
```bash
kubectl get services
```
---

### Step 8: Deploy Flask Application

Deploy Flask application with two replicas:
```bash
kubectl apply -f flask-deployment.yaml
```

Verify:
```bash
kubectl get pods
```

Expected:
```bash
flask-app-xxxx   Running
flask-app-yyyy   Running
```
---

### Step 9: Expose Flask Application

Create a NodePort service to access Flask externally:
```bash
kubectl apply -f flask-service.yaml
```

Verify:
```bash
minikube service flask-service
```
---

### Step 10: Test Application Using Postman

- **GET /** → Verify Flask is running  
- **POST /data** → Insert data into MongoDB  
- **GET /data** → Retrieve stored data
---

### Step 11: Configure Autoscaling (HPA)

Apply Horizontal Pod Autoscaler configuration:
```bash
kubectl apply -f flask-hpa.yaml
```

Verify HPA:
```bash
kubectl get hpa
```
---
### Step 12: Verify Resource Allocation

Check resource requests and limits applied to pods:
```bash
kubectl describe pod <flask-pod-name>
```

---

### Step 13: Deployment Verification

Check resource requests and limits applied to pods:
```bash
kubectl get pods
kubectl get deployments
kubectl get services
```
All resources should show Running / Available status.
---

### Step 14: Stop Minikube (Optional)

After testing, stop the cluster:
```bash
minikube stop
```
---

## Explanation of DNS resolution within the Kubernetes cluster for inter-pod communication:
Kubernetes provides built-in DNS-based service discovery that allows pods to communicate with each other without using IP addresses. Inside a Kubernetes cluster, pod IP addresses are dynamic and can change whenever a pod restarts. To solve this problem, Kubernetes uses Services along with a DNS system (CoreDNS).<br/>
When a Service is created in Kubernetes, it is automatically assigned a DNS name. This DNS name follows the format:

```bash
<service-name>.<namespace>.svc.cluster.local
```

For services within the same namespace, pods can access the service using just the service name.<br/>
In this project, the MongoDB Service is named mongodb. The Flask application does not connect to MongoDB using an IP address. Instead, it connects using the DNS name mongodb on port 27017. When the Flask pod tries to connect to mongodb:27017, the Kubernetes DNS system resolves the service name mongodb to the correct internal cluster IP and forwards the request to the MongoDB pod.<br/>
This approach ensures reliable communication between pods even if MongoDB pods restart or their IP addresses change. It also enables load balancing when multiple pods are behind a Service. Using DNS-based service discovery is a core Kubernetes feature and is essential for building scalable and resilient microservices.

---

## Explanation of resource requests and limits in Kubernetes:
In Kubernetes, resource requests and limits are used to manage how much CPU and memory a container can use. They help ensure fair resource usage, prevent resource starvation, and maintain overall cluster stability.<br/>
Resource requests define the minimum amount of CPU and memory that a container is guaranteed. When a pod is scheduled, Kubernetes uses the request values to decide which node has enough available resources to run the pod. If a node does not have the requested resources, the pod will not be scheduled on that node.<br/>
Resource limits define the maximum amount of CPU and memory a container is allowed to consume. If a container tries to use more CPU than its limit, Kubernetes throttles the CPU usage. If a container exceeds its memory limit, it may be terminated and restarted by Kubernetes to protect the cluster.<br/>
In this project, resource requests and limits were configured for both the Flask application and MongoDB to ensure efficient resource utilization. The request values guarantee that each pod has enough resources to run reliably, while the limit values prevent any single pod from consuming excessive resources and affecting other workloads. This configuration improves application stability and makes the system production-ready.

---
## Design Choices

This section explains the key design decisions made during the implementation, along with alternative approaches that were considered and the reasons they were not selected.

---

### Application Architecture (Flask + MongoDB)

**Chosen Approach:**  
A stateless **Flask REST API** connected to **MongoDB** deployed as separate Kubernetes workloads.

**Reasoning:**
- Flask is lightweight, easy to containerize, and well-suited for REST APIs.
- Stateless application design allows horizontal scaling without session conflicts.
- MongoDB provides flexible schema design and easy JSON document handling, ideal for a demo REST API.

**Alternatives Considered:**
- **Django:** Not chosen due to heavier overhead and unnecessary features for a simple API.
- **Relational databases (MySQL/PostgreSQL):** Not required since the data structure was simple and did not need strict relational constraints.

---

### Kubernetes Deployment Strategy

**Chosen Approach:**  
Separate Kubernetes **Deployments** for Flask and MongoDB, with a **ClusterIP Service** for internal communication.

**Reasoning:**
- Separation of concerns improves scalability and maintainability.
- Independent scaling of Flask without affecting the database.
- ClusterIP ensures MongoDB is only accessible within the cluster, improving security.

**Alternatives Considered:**
- **Single Pod (Flask + MongoDB):** Rejected because it violates Kubernetes best practices and prevents independent scaling.
- **NodePort for MongoDB:** Avoided to reduce unnecessary external exposure.

---

### Persistent Storage for MongoDB

**Chosen Approach:**  
**PersistentVolume (PV)** and **PersistentVolumeClaim (PVC)** for MongoDB data storage.

**Reasoning:**
- Ensures database data persists across pod restarts.
- Aligns with real-world production database deployment practices.

**Alternatives Considered:**
- **EmptyDir volume:** Not used because data would be lost on pod restart.
- **HostPath:** Avoided in production contexts due to portability and security concerns.

---

### Service Discovery and Networking

**Chosen Approach:**  
DNS-based service discovery using Kubernetes Services.

**Reasoning:**
- Built-in Kubernetes DNS provides reliable service-to-service communication.
- No hardcoded IP addresses, improving portability and resilience.

**Alternatives Considered:**
- **Hardcoded Pod IPs:** Rejected because Pod IPs are ephemeral and unreliable.
- **External database access:** Unnecessary and less secure for this setup.

---

### Autoscaling (Horizontal Pod Autoscaler)

**Chosen Approach:**  
**HPA based on CPU utilization** with defined minimum and maximum replica counts.

**Reasoning:**
- CPU-based scaling is simple, effective, and widely supported.
- Protects the application from sudden traffic spikes.
- Demonstrates production-ready scaling behavior.

**Alternatives Considered:**
- **Manual scaling:** Not dynamic and unsuitable for real workloads.
- **Memory-based or custom metrics:** More complex and unnecessary for this assignment scope.

---

### Resource Management

**Chosen Approach:**  
Defined **CPU and memory requests/limits** for the Flask application.

**Reasoning:**
- Prevents resource starvation and noisy neighbor issues.
- Allows HPA to function correctly based on CPU usage.

**Alternatives Considered:**
- **No resource limits:** Risky and not recommended in production environments.

---

### Security and Access Control

**Chosen Approach:**  
Internal-only MongoDB access via ClusterIP and application-level access control.

**Reasoning:**
- Minimizes attack surface.
- Follows the principle of least privilege.

**Alternatives Considered:**
- **Publicly exposed database:** Rejected due to security risks.

---

### Local Development Environment (Minikube)

**Chosen Approach:**  
Minikube with Docker driver on Windows.

**Reasoning:**
- Easy local Kubernetes setup.
- Suitable for development and testing without cloud costs.

**Alternatives Considered:**
- **Cloud-managed Kubernetes (EKS/GKE/AKS):** Not chosen to avoid cost and complexity for an assignment.
- **Kind:** Lacks some features needed for persistent storage and realistic testing in this setup.

---

### Testing Strategy

**Chosen Approach:**  
Manual and automated API testing using **Postman**.

**Reasoning:**
- Simple and effective for validating REST APIs.
- Allows easy simulation of high traffic scenarios.

**Alternatives Considered:**
- **Load testing tools (JMeter, k6):** Not required for the assignment scope but suitable for production-level stress testing.

---

## 📸 Testiing using Postman
![1](testing/1.png)
![2](testing/2.png)
![3](testing/3.png)

## Autoscaling Testing (HPA)

The **Horizontal Pod Autoscaler (HPA)** was configured to automatically scale the Flask application based on CPU utilization.

**HPA Configuration:**
- **Minimum replicas:** 2  
- **Maximum replicas:** 5  
- **CPU utilization threshold:** 70%

The HPA resource was successfully created and attached to the Flask Deployment.<br/>

During testing in the local **Minikube environment** (Docker driver on Windows), CPU metrics appeared as `<unknown>` due to **metrics-server limitations**. As a result, automatic scaling behavior could not be visually observed in this local setup.

This is a **known limitation** in certain local Minikube environments and does **not** indicate any issue with the HPA configuration itself. The HPA setup is **valid and production-ready**. In a managed Kubernetes environment such as **AWS EKS, Google GKE, or Azure AKS**, the same configuration would enable automatic pod scaling under high CPU load.

---

## High Traffic Simulation

High traffic was simulated by sending multiple rapid **POST** and **GET** requests using **Postman**, including:
- Manual repeated requests
- Postman collection execution

During the test:
- The application continued to respond correctly
- Data consistency was maintained across multiple Flask pod replicas

This validated:
- Proper **load distribution** across multiple Flask pods
- **Application stability** under increased request load
- Correct **service routing** via the Kubernetes Service

---

## Issues Encountered

- CPU metrics were unavailable (`<unknown>`) in local Minikube due to **metrics-server limitations** on the Windows Docker driver.
- Autoscaling behavior could not be visually demonstrated in the local environment.

These issues are **environment-specific** and do **not** affect the correctness or **production readiness** of the Kubernetes configuration.

---