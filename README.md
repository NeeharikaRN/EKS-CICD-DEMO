# CI/CD Demo: Python & Java → Docker Hub → Amazon EKS (GitHub Actions)

Two small apps, two independent pipelines, one EKS cluster (`Demo`).

```
eks-cicd-demo/
├── .github/workflows/
│   ├── python-cicd.yml     # runs only when python-app/** changes
│   └── java-cicd.yml       # runs only when java-app/** changes
├── python-app/             # Flask + gunicorn, pytest, flake8
│   ├── app.py
│   ├── tests/test_app.py
│   ├── requirements.txt / requirements-dev.txt
│   ├── Dockerfile
│   └── k8s/deployment.yaml # Deployment (3 replicas) + LoadBalancer Service
└── java-app/               # Spring Boot 3, Java 21, JUnit + MockMvc
    ├── pom.xml
    ├── src/main/java/...   # HelloController.java
    ├── src/test/java/...   # HelloControllerTest.java
    ├── Dockerfile          # multi-stage build
    └── k8s/deployment.yaml
```

## Pipeline flow (each app)

```
push / PR ──► lint & test ──► build & push image to Docker Hub ──► [approval] ──► deploy to EKS
              (CI, every PR)   (main only, tagged with commit SHA)   production    rollout status
```

## One-time setup

1. **Push this folder to a new GitHub repository** (branch `main`).
2. **Docker Hub:** Account Settings → Personal access tokens → create a token (Read & Write).
   Repositories `python-demo` and `java-demo` are created automatically on first push.
3. **GitHub secrets** (Settings → Secrets and variables → Actions):

   | Secret | Value |
   |---|---|
   | `DOCKERHUB_USERNAME` | your Docker Hub username (e.g. `neeharikarn`) |
   | `DOCKERHUB_TOKEN` | the Docker Hub access token |
   | `AWS_ACCESS_KEY_ID` | IAM user key with access to the `Demo` cluster |
   | `AWS_SECRET_ACCESS_KEY` | matching secret key |

   > Using temporary lab credentials? Also add `AWS_SESSION_TOKEN` and add
   > `aws-session-token: ${{ secrets.AWS_SESSION_TOKEN }}` to the
   > *Configure AWS credentials* step in both workflows.
4. **GitHub environment:** Settings → Environments → New environment `production` →
   add yourself as a *Required reviewer* (this creates the approval gate).
5. **Region:** set `AWS_REGION` at the top of both workflow files to your cluster's region.
6. **Cluster access:** the IAM identity used by the pipeline must be allowed into the cluster.
   If it is not the identity that created the cluster, grant it access:

   ```bash
   aws eks create-access-entry --cluster-name Demo --principal-arn <IAM_USER_OR_ROLE_ARN>
   aws eks associate-access-policy --cluster-name Demo --principal-arn <IAM_USER_OR_ROLE_ARN> \
     --policy-arn arn:aws:eks::aws:policy/AmazonEKSClusterAdminPolicy --access-scope type=cluster
   ```

## Run locally (optional)

```bash
# Python
cd python-app && pip install -r requirements-dev.txt && pytest -v
docker build -t python-demo . && docker run -p 8080:8080 python-demo

# Java
cd java-app && mvn verify
docker build -t java-demo . && docker run -p 8081:8080 java-demo
```

## Demo script (~15 min)

1. **Show v1 running**
   ```bash
   aws eks update-kubeconfig --name Demo --region <region>
   kubectl get deploy,pods,svc
   curl http://<python-demo-EXTERNAL-IP>/
   ```
   The `pod` field changes between calls → load balancing across 3 replicas.

2. **Rolling update live** – in a second terminal:
   ```bash
   while true; do curl -s http://<python-demo-EXTERNAL-IP>/; echo; sleep 1; done
   ```
   Change `VERSION = "v1"` → `"v2"` in `python-app/app.py`, commit, push.
   Watch the Actions tab → approve the `production` deployment → the loop switches v1 → v2 with no downtime.

3. **Path filters** – only the *Python* pipeline ran; the Java one did not.

4. **Java** – change `VERSION` in `HelloController.java` to `"v2"` and push. Only the Java pipeline runs.
   Point out the Maven cache, test-report artifact and multi-stage Docker build.

5. **Rollback**
   ```bash
   kubectl rollout history deployment/python-demo
   kubectl rollout undo deployment/python-demo
   ```

6. **Failure demo (optional)** – change the expected value in a test, push.
   The pipeline turns red, nothing is pushed or deployed, production is untouched.

## Clean up (avoid AWS charges)

```bash
kubectl delete -f python-app/k8s/deployment.yaml -f java-app/k8s/deployment.yaml
```
This removes the AWS load balancers created by the Services. Delete the cluster separately if no longer needed.
