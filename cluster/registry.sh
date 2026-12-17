#!/usr/bin/env bash
# Local OCI registry on the kind network (host: localhost:5001, in-cluster: kind-registry:5000)
set -euo pipefail
reg_name=kind-registry; reg_port=5001
if [ "$(docker inspect -f '{{.State.Running}}' "$reg_name" 2>/dev/null || true)" != true ]; then
  docker run -d --restart=always -p "127.0.0.1:${reg_port}:5000" --network bridge --name "$reg_name" registry:2
fi
[ "$(docker inspect -f '{{json .NetworkSettings.Networks.kind}}' "$reg_name")" = "null" ] && docker network connect kind "$reg_name" || true
for node in $(kind get nodes --name mlops); do
  docker exec "$node" mkdir -p /etc/containerd/certs.d/localhost:${reg_port}
  cat <<TOML | docker exec -i "$node" tee /etc/containerd/certs.d/localhost:${reg_port}/hosts.toml >/dev/null
[host."http://${reg_name}:5000"]
TOML
done
kubectl apply -f - <<CM
apiVersion: v1
kind: ConfigMap
metadata: { name: local-registry-hosting, namespace: kube-public }
data:
  localRegistryHosting.v1: |
    host: "localhost:${reg_port}"
    help: "https://kind.sigs.k8s.io/docs/user/local-registry/"
CM
