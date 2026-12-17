# Nemotron 3.5 Bolt E4B on kind + KServe + Triton (fake RTX PRO 6000 x2)

Cluster: kind `mlops` (control-plane 3 GB, mlops-worker 9 GB [GPU], mlops-worker2 5 GB [platform]), K8s v1.37.
Stack: cert-manager, Istio, KServe (RawDeployment), Kubeflow Pipelines 2.18.3, SeaweedFS (S3), MLflow, Sigstore policy-controller, run:ai fake-gpu-operator.

Phone/LAN: http://192.168.1.33:8080  (chat page; API at /v2/models/bolt/generate and /generate_stream)

Key digests: image sha256:c78ffcea... (r2, signed+SBOM attested), weights HF rev f42033d1... (6.18 GB GGUF in s3://models/).
Evidence: evidence/ (fake GPU scheduling proof, fake nvidia-smi, vLLM-backend failure log).

Disk is the constraint (124 GB partition, ~7 GB free). Never run bolt-cpu and bolt-gpu at the same time:
each copies 6 GB of weights into an emptyDir.
  GPU track:  kubectl -n models scale deploy bolt-cpu-predictor --replicas=0 ; kubectl -n models scale deploy bolt-gpu-predictor --replicas=1
  back:       kubectl -n models scale deploy bolt-gpu-predictor --replicas=0 ; kubectl -n models scale deploy bolt-cpu-predictor --replicas=1

Cloudflare (needs your domain + tunnel token):
  kubectl -n models create secret generic cloudflared-token --from-literal=token=<TOKEN>
  kubectl apply -f serving/cloudflared.yaml
  Dashboard: tunnel public hostname bolt.<domain> -> http://istio-ingress.istio-system.svc:80 ; add a Cloudflare Access (email OTP) app.

UIs: kubectl -n kubeflow port-forward svc/ml-pipeline-ui 8081:80 ; kubectl -n mlops port-forward svc/mlflow 5000:5000
Teardown: kind delete cluster --name mlops ; docker rm -f kind-registry
