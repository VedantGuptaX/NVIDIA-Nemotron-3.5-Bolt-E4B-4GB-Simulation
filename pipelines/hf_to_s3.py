"""Stream files from the Hugging Face Hub straight into an S3 bucket (no local disk)."""
import json, os, sys, requests, boto3
from boto3.s3.transfer import TransferConfig

def stream(repo, rev, files, bucket, prefix, endpoint, key, secret, token=None):
    s3 = boto3.client("s3", endpoint_url=endpoint, aws_access_key_id=key, aws_secret_access_key=secret, region_name="us-east-1")
    hdr = {"Authorization": f"Bearer {token}"} if token else {}
    cfg = TransferConfig(multipart_threshold=64 << 20, multipart_chunksize=64 << 20, max_concurrency=2)
    out = []
    for f in files:
        dest = f"{prefix}/{f}"
        url = f"https://huggingface.co/{repo}/resolve/{rev}/{f}"
        with requests.get(url, headers=hdr, stream=True, timeout=60) as r:
            r.raise_for_status()
            size = int(r.headers.get("content-length", 0))
            try:
                if s3.head_object(Bucket=bucket, Key=dest)["ContentLength"] == size:
                    print("skip (already present)", dest, flush=True); out.append(dest); continue
            except Exception:
                pass
            print(f"upload {repo}@{rev[:8]}:{f} -> s3://{bucket}/{dest} ({size/1e9:.2f} GB)", flush=True)
            r.raw.decode_content = True
            s3.upload_fileobj(r.raw, bucket, dest, Config=cfg)
        out.append(dest)
    return out

if __name__ == "__main__":
    a = json.loads(sys.argv[1])
    print(json.dumps(stream(**a)))
