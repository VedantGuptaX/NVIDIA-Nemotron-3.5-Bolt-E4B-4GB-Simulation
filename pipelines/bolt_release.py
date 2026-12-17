"""KFP v2 pipeline: bolt-release  (download -> verify signature -> register in MLflow -> deploy -> smoke test)."""
import sys
from kfp import dsl, compiler, kubernetes

BASE = "python:3.12-slim"


@dsl.component(base_image=BASE, packages_to_install=["requests", "boto3"])
def hf_download(model_repo: str, revision: str, filename: str, aux_repo: str, aux_files: str, s3_endpoint: str,
                bucket: str, prefix_root: str) -> str:
    """Stream weights from Hugging Face straight into the bucket (no local disk)."""
    import os, requests, boto3
    from boto3.s3.transfer import TransferConfig
    s3 = boto3.client("s3", endpoint_url=s3_endpoint, region_name="us-east-1",
                      aws_access_key_id=os.environ["AWS_ACCESS_KEY_ID"], aws_secret_access_key=os.environ["AWS_SECRET_ACCESS_KEY"])
    cfg = TransferConfig(multipart_threshold=64 << 20, multipart_chunksize=64 << 20, max_concurrency=2)

    def copy(repo, rev, f, dest):
        with requests.get(f"https://huggingface.co/{repo}/resolve/{rev}/{f}", stream=True, timeout=60) as r:
            r.raise_for_status()
            size = int(r.headers.get("content-length", 0))
            try:
                if s3.head_object(Bucket=bucket, Key=dest)["ContentLength"] == size:
                    print("already present:", dest); return
            except Exception:
                pass
            print("uploading", dest, size)
            r.raw.decode_content = True
            s3.upload_fileobj(r.raw, bucket, dest, Config=cfg)

    prefix = f"{prefix_root}/{revision}"
    copy(model_repo, revision, filename, f"{prefix}/{filename}")
    aux_rev = requests.get(f"https://huggingface.co/api/models/{aux_repo}", timeout=30).json()["sha"]
    for f in aux_files.split(","):
        copy(aux_repo, aux_rev, f, f"{prefix}/hf/{f}")
    return f"s3://{bucket}/{prefix}"


@dsl.component(base_image=BASE, packages_to_install=["requests"])
def verify_image(image_ref: str, cosign_pub: str, require_sbom: bool) -> str:
    """cosign verify (signature) and verify-attestation (SBOM) before anything is registered or deployed."""
    import os, stat, subprocess, requests
    tag = requests.get("https://api.github.com/repos/sigstore/cosign/releases/latest", timeout=30).json()["tag_name"]
    b = requests.get(f"https://github.com/sigstore/cosign/releases/download/{tag}/cosign-linux-amd64", timeout=120).content
    open("/tmp/cosign", "wb").write(b); os.chmod("/tmp/cosign", 0o755)
    open("/tmp/cosign.pub", "w").write(cosign_pub)
    common = ["/tmp/cosign"]
    flags = ["--key", "/tmp/cosign.pub", "--allow-insecure-registry", "--insecure-ignore-tlog=true"]
    subprocess.run(common + ["verify"] + flags + [image_ref], check=True)
    if require_sbom:
        subprocess.run(common + ["verify-attestation", "--type", "spdxjson"] + flags + [image_ref], check=True)
    return image_ref


@dsl.component(base_image=BASE, packages_to_install=["mlflow"])
def register_mlflow(tracking_uri: str, model_name: str, image_ref: str, weights_uri: str, hf_revision: str,
                    quant: str, target_gpu: str) -> str:
    """Create a registered-model version that records image digest, signature status and weights location."""
    import mlflow
    from mlflow import MlflowClient
    mlflow.set_tracking_uri(tracking_uri)
    c = MlflowClient()
    try:
        c.create_registered_model(model_name, description="NVIDIA Nemotron 3.5 Bolt E4B (GGUF) served by Triton")
    except Exception:
        pass
    mv = c.create_model_version(model_name, source=weights_uri, tags={
        "image": image_ref, "image_digest": image_ref.split("@")[-1], "signature": "cosign-verified",
        "sbom": "spdxjson-attested", "s3_uri": weights_uri, "hf_revision": hf_revision, "quant": quant,
        "target_gpu": target_gpu})
    c.set_registered_model_alias(model_name, "staging", mv.version)
    return str(mv.version)


@dsl.component(base_image=BASE, packages_to_install=["mlflow", "kubernetes", "pyyaml"])
def deploy(tracking_uri: str, model_name: str, template: str, namespace: str) -> str:
    """Resolve @staging from MLflow, render both InferenceServices, apply them (server-side)."""
    import string, yaml, mlflow
    from mlflow import MlflowClient
    from kubernetes import client, config, dynamic
    mlflow.set_tracking_uri(tracking_uri)
    mv = MlflowClient().get_model_version_by_alias(model_name, "staging")
    image, s3_uri = mv.tags["image"], mv.tags["s3_uri"]
    print("deploying", image, s3_uri, "(model version", mv.version, ")")
    docs = [d for d in yaml.safe_load_all(string.Template(template).substitute(IMAGE=image, STORAGE_URI=s3_uri)) if d]
    config.load_incluster_config()
    dyn = dynamic.DynamicClient(client.ApiClient())
    import json
    for d in docs:
        res = dyn.resources.get(api_version=d["apiVersion"], kind=d["kind"])
        dyn.server_side_apply(res, body=json.dumps(d), name=d["metadata"]["name"], namespace=namespace,
                              field_manager="kfp-bolt-release", force_conflicts=True,
                              content_type="application/apply-patch+yaml")
        print("applied", d["kind"], d["metadata"]["name"])
    return mv.version


@dsl.component(base_image=BASE, packages_to_install=["requests", "mlflow", "kubernetes"])
def smoke_test(tracking_uri: str, model_name: str, version: str, namespace: str, timeout_s: int) -> str:
    """Wait for the CPU endpoint, ask it something, then promote the version to @production."""
    import time, requests
    from mlflow import MlflowClient
    import mlflow
    url = f"http://bolt-cpu-predictor.{namespace}.svc.cluster.local"
    t0 = time.time()
    while time.time() - t0 < timeout_s:
        try:
            if requests.get(f"{url}/v2/models/bolt/ready", timeout=5).status_code == 200:
                break
        except Exception:
            pass
        time.sleep(15)
    else:
        raise RuntimeError("bolt-cpu never became ready")
    r = requests.post(f"{url}/v2/models/bolt/generate", timeout=300, json={
        "text_input": "In one short sentence, what is Kubernetes?", "parameters": {"max_tokens": 48}})
    r.raise_for_status()
    text = r.json()["text_output"]
    print("model said:", text)
    assert text.strip(), "empty completion"
    mlflow.set_tracking_uri(tracking_uri)
    MlflowClient().set_registered_model_alias(model_name, "production", version)
    return text


@dsl.pipeline(name="bolt-release", description="Nemotron 3.5 Bolt E4B: fetch weights, verify signed image, register, deploy, smoke test")
def bolt_release(image_ref: str, cosign_pub: str, template: str,
                 model_repo: str = "nvidia/NVIDIA-Nemotron-3.5-Bolt-E4B-4GB",
                 revision: str = "f42033d1f1cbbb6c01610ee05d33644e7a611f49",
                 filename: str = "Nemotron-3.5-Bolt-E4B-Q4_K_M.gguf",
                 aux_repo: str = "nvidia/NVIDIA-Nemotron-3.5-Bolt-E4B-BF16",
                 aux_files: str = "config.json,generation_config.json,tokenizer.json,tokenizer_config.json,chat_template.jinja",
                 s3_endpoint: str = "http://s3.mlops.svc:8333", bucket: str = "models",
                 tracking_uri: str = "http://mlflow.mlops.svc:5000", model_name: str = "nemotron-3.5-bolt-e4b",
                 namespace: str = "models", smoke_timeout_s: int = 1500):
    dl = hf_download(model_repo=model_repo, revision=revision, filename=filename, aux_repo=aux_repo, aux_files=aux_files,
                     s3_endpoint=s3_endpoint, bucket=bucket, prefix_root="nemotron-3.5-bolt-e4b-4gb")
    kubernetes.use_secret_as_env(dl, secret_name="s3-creds",
                                 secret_key_to_env={"AWS_ACCESS_KEY_ID": "AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY": "AWS_SECRET_ACCESS_KEY"})
    dl.set_memory_limit("1G")
    ver = verify_image(image_ref=image_ref, cosign_pub=cosign_pub, require_sbom=True)
    reg = register_mlflow(tracking_uri=tracking_uri, model_name=model_name, image_ref=ver.output, weights_uri=dl.output,
                          hf_revision=revision, quant="Q4_K_M", target_gpu="NVIDIA-RTX-PRO-6000-Blackwell")
    dep = deploy(tracking_uri=tracking_uri, model_name=model_name, template=template, namespace=namespace)
    dep.after(reg)
    smoke = smoke_test(tracking_uri=tracking_uri, model_name=model_name, version=dep.output, namespace=namespace,
                       timeout_s=smoke_timeout_s)

    for t in (dl, ver, reg, dep, smoke):
        kubernetes.add_node_selector(t, label_key="role", label_value="platform")


if __name__ == "__main__":
    compiler.Compiler().compile(bolt_release, sys.argv[1] if len(sys.argv) > 1 else "bolt_release.yaml")
