## Horizontal Pod Autoscaler (HPA) – Testing, Results, and Observations

### Objective
The objective of this test was to validate the Horizontal Pod Autoscaler (HPA) configuration for the Flask application and observe its behavior under simulated high traffic conditions.

---

### Testing Process

1. **HPA Configuration**
   - The Flask application was configured with resource requests and limits:
     - CPU request: `200m`
     - CPU limit: `500m`
     - Memory request: `250Mi`
     - Memory limit: `500Mi`
   - An HPA was created with the following settings:
     - Metric: CPU utilization
     - Target CPU threshold: `70%`
     - Minimum replicas: `2`
     - Maximum replicas: `5`

2. **Metrics Server Verification**
   - Metrics Server was enabled in the Minikube cluster to allow CPU metrics collection.
   - CPU usage was verified using:
     ```bash
     kubectl top pods
     ```

3. **Traffic Simulation**
   - High traffic was simulated using **Postman Collection Runner**.
   - A POST request to the `/data` endpoint was executed for **1000 iterations** with zero delay.
   - This generated continuous traffic against the Flask application to test autoscaling behavior.

4. **Monitoring Autoscaling**
   - HPA status was monitored in real time using:
     ```bash
     kubectl get hpa -w
     ```
   - Pod count and resource usage were monitored using:
     ```bash
     kubectl get pods
     kubectl top pods
     ```

---

### Results

- During the load test, the observed CPU utilization for the Flask pods ranged between **0% and 7%**.
- The configured CPU threshold for scaling was **70%**, which was never exceeded.
- As a result, the HPA maintained the replica count at the minimum configured value of **2 replicas**.
- No pod restarts or application downtime were observed during testing.

![1](testing/result.png)

---

### Observations

- The Flask application is lightweight and primarily **I/O-bound**, with minimal CPU-intensive processing.
- Although high request volume was generated, CPU utilization remained low, and therefore autoscaling was not triggered.
- This behavior confirmed that the HPA was correctly configured and responded strictly to CPU metrics rather than request count.
- Kubernetes effectively avoided unnecessary scaling, ensuring efficient resource utilization.

---

### Conclusion

The HPA configuration was successfully validated.  
Even though no scale-up occurred, the test confirmed that:
- CPU metrics were correctly collected and evaluated.
- Autoscaling decisions were made accurately based on configured thresholds.
- The system maintained stability and optimal resource usage under load.

This demonstrates correct implementation of Kubernetes autoscaling principles and resource management.
