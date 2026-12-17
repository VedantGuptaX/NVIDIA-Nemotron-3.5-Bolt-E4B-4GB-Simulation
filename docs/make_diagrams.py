import sys, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT = sys.argv[1]
C = dict(bg="#ffffff", ink="#1f2933", mute="#52606d", blue="#dbeafe", blueE="#2563eb", green="#dcfce7", greenE="#16a34a",
         amber="#fef3c7", amberE="#d97706", red="#fee2e2", redE="#dc2626", purple="#ede9fe", purpleE="#7c3aed",
         gray="#f1f5f9", grayE="#64748b", teal="#ccfbf1", tealE="#0d9488")

def canvas(w, h, title, sub=None):
    fig, ax = plt.subplots(figsize=(w/10, h/10), dpi=120)
    ax.set_xlim(0, w); ax.set_ylim(0, h); ax.axis("off"); fig.patch.set_facecolor(C["bg"])
    ax.text(w/2, h-2.2, title, ha="center", va="center", fontsize=21, fontweight="bold", color=C["ink"])
    if sub: ax.text(w/2, h-4.9, sub, ha="center", va="center", fontsize=11.5, color=C["mute"])
    return fig, ax

def box(ax, x, y, w, h, title=None, lines=(), fc="gray", dashed=False, tsize=11, lsize=9, bold=True, align="center", r=0.8, lw=1.6, ty=None):
    ec = C[fc + "E"]; f = C[fc]
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=f, ec=ec, lw=lw, ls="--" if dashed else "-"))
    lines = lines or (); n = len(lines); lh = lsize * 0.17
    if title and not lines and ty is not None:
        ax.text(x+w/2, y+h-ty, title, ha="center", va="top", fontsize=tsize, fontweight="bold", color=C["ink"])
    elif title and not lines:
        ax.text(x+w/2, y+h/2, title, ha="center", va="center", fontsize=tsize, fontweight="bold" if bold else "normal", color=C["ink"], linespacing=1.3)
    elif title:
        ax.text(x+w/2 if align=="center" else x+1, y+h-(ty or 1.3), title, ha=align, va="top", fontsize=tsize, fontweight="bold", color=C["ink"])
        top = y+h-(ty or 1.3)-tsize*0.2-0.6
        for i, l in enumerate(lines):
            ax.text(x+w/2 if align=="center" else x+1, top-i*lh*1.25, l, ha=align, va="top", fontsize=lsize, color=C["ink"])

def frame(ax, x, y, w, h, label, ec="grayE", dashed=False, lsize=11.5, fill=None):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.2", fc=fill or "none", ec=C[ec], lw=2.0, ls="--" if dashed else "-"))
    ax.text(x+1.2, y+h-1.0, label, ha="left", va="top", fontsize=lsize, fontweight="bold", color=C[ec])

def arrow(ax, p, q, color="ink", label=None, lpos=0.5, dashed=False, rad=0.0, lw=1.9, loff=(0, 0.9), fs=9, ms=14, lbg=True):
    a = FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=ms, lw=lw, color=C.get(color, color), ls="--" if dashed else "-",
                        connectionstyle=f"arc3,rad={rad}", shrinkA=2, shrinkB=2)
    ax.add_patch(a)
    if label:
        mx = p[0] + (q[0]-p[0])*lpos + loff[0]; my = p[1] + (q[1]-p[1])*lpos + loff[1]
        ax.text(mx, my, label, ha="center", va="center", fontsize=fs, color=C["ink"], fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="none", alpha=0.92) if lbg else None)

def num(ax, x, y, n, color="blueE"):
    ax.add_patch(plt.Circle((x, y), 1.05, fc=C[color], ec="white", lw=1.5, zorder=5))
    ax.text(x, y, str(n), ha="center", va="center", fontsize=10, fontweight="bold", color="white", zorder=6)

def save(fig, name):
    fig.savefig(f"{OUT}/{name}", format="jpeg", dpi=120, pil_kwargs={"quality": 93}, facecolor=C["bg"])
    plt.close(fig)

# ───────────────────────── 1. ARCHITECTURE ─────────────────────────
def architecture():
    W, H = 200, 138
    OY = 14
    fig, ax = canvas(W, H, "Nemotron 3.5 Bolt E4B on Kubernetes — deployment architecture",
                     "kind cluster 'mlops' (K8s v1.37) · KServe RawDeployment · Triton · 2 fake RTX PRO 6000 GPUs · everything on one laptop")
    def B(x, y, w, h, *a, **k): box(ax, x, y+OY, w, h, *a, **k)
    def F(x, y, w, h, *a, **k): frame(ax, x, y+OY, w, h, *a, **k)
    def A(p, q, *a, **k): arrow(ax, (p[0], p[1]+OY), (q[0], q[1]+OY), *a, **k)
    def N(x, y, n, c="blueE"): num(ax, x, y+OY, n, c)
    # left column
    B(3, 88, 28, 12, "Cloudflare  (pending)", ["Access (email OTP) + Tunnel", "bolt.<your-domain>"], "gray", dashed=True, lsize=8.4, tsize=10)
    B(3, 66, 28, 14, "Phone", ["Wi-Fi: 192.168.1.33:8080", "(plain HTTP, same network)"], "purple", lsize=8.6, tsize=10.5)
    A((17, 88), (17, 80.2), "grayE", dashed=True)
    ax.text(18.5, 84.2+OY, "mobile data", fontsize=8, color=C["mute"], va="center")
    B(3, 44, 28, 16, "Hugging Face Hub", ["Bolt-E4B-4GB (Q4_K_M GGUF,", "6.18 GB) + BF16 repo", "(tokenizer, config)", "rev f42033d1…"], "amber", lsize=8.4, tsize=10)
    F(2, 2, 30, 38, "Host \"CI\" (laptop shell)", "tealE", lsize=10.5)
    for i, (t, l) in enumerate([("Dockerfile + llama.cpp", "AVX-512 static llama-server"), ("crane append", "layer onto 28 GB NVIDIA base"),
                                ("cosign sign + attest", "legacy .sig, SBOM via syft"), ("hf_to_s3 / KFP", "streams weights to S3")]):
        B(4, 28.4-i*8.4, 26, 7.0, t, [l], "teal", tsize=9.4, lsize=8.2, ty=0.8)
    # laptop frame
    F(36, 2, 162, 112, "Laptop — Ubuntu · i5-1135G7 (4C/8T, AVX-512) · 15 GiB RAM · no NVIDIA GPU · Docker 29", "grayE")
    B(40, 100, 52, 11, "kind-registry  (registry:2)", ["host localhost:5001 · in-cluster 172.18.0.5:5000", "bolt-triton@sha256:c78ffcea… (signed + SBOM)", "12 GB compressed (28 GB unpacked on node)"], "teal", lsize=8.3, tsize=10)
    B(96, 100, 44, 11, "Docker network 'kind'", ["host :8080 → control-plane :30080", "swap 6 GB · inotify limits raised"], "gray", lsize=8.4, tsize=10)
    F(39, 5, 156, 92, "kind 'mlops' · K8s v1.37", "blueE")
    # control plane
    F(41, 9, 28, 83, "control-plane (3 GB)", "grayE", lsize=10)
    B(43, 77, 24, 12, "Control plane", ["apiserver · etcd · scheduler", "controller-mgr · kube-proxy"], "gray", lsize=8.2, tsize=9.6)
    B(43, 62, 24, 13, "NodePort 30080", ["Service istio-ingress", "published on host :8080"], "blue", lsize=8.4, tsize=9.6)
    B(43, 44, 24, 12, "metrics-server", ["kubectl top nodes / pods"], "gray", lsize=8.4, tsize=9.6)
    # GPU worker
    F(72, 9, 56, 83, "mlops-worker [gpu] (9 GB) · 2 fake GPUs", "redE", lsize=10)
    B(74, 76, 52, 13, "Fake GPU operator (run:ai)", ["DaemonSets: device-plugin · dcgm-exporter", "status-updater · topology-server", "→ nvidia.com/gpu: 2 (RTX PRO 6000, 98304 MiB)"], "red", lsize=8.2, tsize=9.6)
    B(74, 52, 52, 17, "bolt-cpu-predictor  (KServe ISVC)", ["Triton 2.75 · model 'bolt' (Python backend)", "supervises llama-server (Q4_K_M, AVX-512)", "requests nvidia.com/gpu: 1 · limit 8 GiB", "storage-initializer → /mnt/models (6.2 GB)"], "green", lsize=8.2, tsize=9.6)
    B(74, 33, 52, 17, "bolt-gpu-predictor  (scaled to 0 idle)", ["Triton · model 'bolt_vllm' (vLLM backend)", "scheduled on fake GPU, weights from S3", "→ stops at CUDA init (no real device)", "run alone: disk fits one weights copy"], "amber", lsize=8.2, tsize=9.6)
    B(74, 20, 52, 10, "triton-prepuller (DaemonSet)", ["pre-pulls the ~28 GB Triton+vLLM image"], "gray", lsize=8.2, tsize=9.6)
    B(74, 11, 52, 7, "2 × NVIDIA RTX PRO 6000 (simulated, 96 GB)", None, "red", tsize=9.2)
    # platform worker
    F(131, 9, 62, 83, "mlops-worker2 [platform] (5 GB)", "purpleE", lsize=10)
    cells = [(79, "KServe controller · cert-manager", "RawDeployment · Triton ServingRuntimes", "blue"),
             (68.5, "Istio  (istiod + ingress gateway)", "VirtualService: / → chat-ui · /v2/ → bolt-cpu", "blue"),
             (58, "Kubeflow Pipelines 2.18.3", "api · UI · Argo · MySQL · MLMD", "purple"),
             (47.5, "SeaweedFS  (S3 API)", "buckets: models (weights) · mlflow", "amber"),
             (37, "MLflow registry", "nemotron-3.5-bolt-e4b v1, v2 · staging/production", "green"),
             (26.5, "Sigstore policy-controller", "only cosign-signed images in ns 'models'", "red"),
             (16, "chat-ui (nginx) · cloudflared", "phone chat page · tunnel connector (needs token)", "gray")]
    for y, t, l, c in cells:
        B(133, y, 58, 8.6, t, [l], c, tsize=9.4, lsize=8.1, ty=0.9)
    # arrows
    A((31, 72), (43, 72), "purpleE", lw=2.4)
    A((67, 72), (133, 72.8), "blueE", lw=2.4)
    ax.text(100, 74.4+OY, "NodePort → Istio ingress gateway", ha="center", fontsize=8.6, fontweight="bold", color=C["blueE"])
    A((133, 70), (127, 66.5), "blueE", lw=2.2)
    A((133, 62), (127, 62), "purpleE", lw=2.2)
    A((133, 53), (127, 53), "amberE", lw=2.2)
    A((133, 49), (127, 46), "amberE", lw=2.0)
    A((86, 100), (86, 92.6), "tealE", lw=2.2)
    # badges
    N(31, 72, 1, "purpleE"); N(100, 72.8, 2); N(130.2, 69.5, 3); N(130.2, 62, 8, "purpleE"); N(130.2, 53, 7, "amberE")
    N(17, 60, 4, "amberE"); N(190, 56, 4, "amberE"); N(30.5, 38, 5, "tealE"); N(91.5, 109, 5, "tealE"); N(86, 94.5, 6, "tealE")
    # legend
    box(ax, 2, 0.5, 196, 11.2, None, [], "gray", r=1)
    L = ["①  phone → host :8080 (LAN)           ②  kind NodePort 30080 → Istio ingress gateway           ③  VirtualService '/v2/' → bolt-cpu-predictor → llama-server",
         "④  KFP hf-download: Hugging Face → S3 (streamed, no local disk)        ⑤  host builds layer, crane-appends to NVIDIA base, cosign signs → registry",
         "⑥  node pulls image by digest (policy-controller verifies signature)        ⑦  KServe storage-initializer: S3 → /mnt/models        ⑧  KFP deploy: MLflow @staging → InferenceService"]
    for i, l in enumerate(L):
        ax.text(4, 9.3-i*3.3, l, fontsize=8.7, color=C["ink"], va="center")
    save(fig, "01-architecture.jpg")

# ───────────────────────── 2. REQUEST FLOW ─────────────────────────
def request_flow():
    W, H = 200, 120
    fig, ax = canvas(W, H, "How a request flows and how the model responds",
                     "Streaming chat from the phone → Triton (Python backend) → llama.cpp on the laptop CPU  ·  and the GPU/vLLM branch")
    lanes = [("Phone\n(browser)", 12, "purple"), ("Cloudflare\nor Wi-Fi LAN", 38, "gray"), ("Istio ingress\ngateway", 64, "blue"),
             ("chat-ui\n(nginx)", 88, "gray"), ("Triton  :8080\nmodel 'bolt'", 118, "green"), ("llama-server\n127.0.0.1:8081", 150, "amber"), ("GGUF Q4_K_M\nCPU AVX-512", 180, "red")]
    for name, x, c in lanes:
        box(ax, x-9, 100, 18, 9, name, None, c, tsize=9.6)
        ax.plot([x, x], [100, 31], color=C[c+"E"], lw=1.3, ls=(0, (4, 4)), zorder=0)
    x = {n.split("\n")[0]: v for n, v, _ in lanes}
    X = [l[1] for l in lanes]
    steps = [
      (0, 1, 94, "1  GET /   (open page)", "blueE"),
      (1, 2, 90, "2  :8080 NodePort 30080 / tunnel", "grayE"),
      (2, 3, 86, "3  VirtualService '/' → chat-ui", "blueE"),
      (3, 0, 82, "4  index.html (chat page)", "greenE"),
      (0, 1, 75, "5  POST /v2/models/bolt/generate_stream  {text_input, max_tokens}", "purpleE"),
      (1, 2, 71, "6  forward (HTTP)", "grayE"),
      (2, 4, 67, "7  VirtualService '/v2/' → bolt-cpu-predictor:80 → :8080", "blueE"),
      (4, 5, 61, "8  execute(): thread → POST /v1/chat/completions (stream, conversational_mode)", "greenE"),
      (5, 6, 55, "9  tokenize + decode (6 threads, mmap 6.2 GB weights)", "amberE"),
      (6, 5, 50, "10  next token", "redE"),
      (5, 4, 45, "11  SSE chunk  {delta.content}", "amberE"),
      (4, 2, 40, "12  response_sender.send(text_output)  → SSE 'data: {…}'", "greenE"),
      (2, 1, 36, "13  stream passes through gateway", "blueE"),
      (1, 0, 32, "14  tokens appear live in the chat bubble", "purpleE"),
    ]
    for a, b, y, t, col in steps:
        arrow(ax, (X[a]+(1 if X[b]>X[a] else -1), y), (X[b]+(-1 if X[b]>X[a] else 1), y), col, None, lw=2.0)
        mx = (X[a]+X[b])/2
        ax.text(mx, y+1.5, t, ha="center", va="bottom", fontsize=8.6, color=C["ink"], fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.95))
    # loop bracket
    ax.add_patch(FancyBboxPatch((112, 44.2), 76, 15.8, boxstyle="round,pad=0,rounding_size=1", fc="none", ec=C["amberE"], lw=1.6, ls="--"))
    ax.text(188, 43.4, "repeat for every generated token (≈ 6–10 tok/s on this CPU)", fontsize=8.6, color=C["amberE"], fontweight="bold", va="top", ha="right")
    # end
    box(ax, 112, 25, 78, 5.2, "final chunk → TRITONSERVER_RESPONSE_COMPLETE_FINAL → stream closes", None, "green", tsize=9)
    # side: non-streaming + gpu track
    box(ax, 3, 6, 90, 20, "Other endpoints on the same Triton", None, "gray", tsize=10.5, ty=1.0)
    for i, l in enumerate(["POST /v2/models/bolt/generate  → one JSON answer (full text), ~2.5 s for a short reply",
                           "GET  /v2/models/bolt/ready        → readiness probe (waits for llama-server /health)",
                           "Models are loaded explicitly: --model-control-mode=explicit --load-model=bolt",
                           "System prompt / thinking off: reasoning-budget 0, chat_template_kwargs conversational_mode"]):
        ax.text(5, 20.2-i*3.6, "•  "+l, fontsize=8.6, color=C["ink"], va="center")
    box(ax, 96, 6, 98, 17.5, "GPU / vLLM branch  (isvc bolt-gpu, model 'bolt_vllm')", None, "red", tsize=10.5, ty=1.0)
    for i, l in enumerate(["Triton vLLM backend → AsyncLLMEngine → GGUF from /mnt/models + tokenizer from /mnt/models/hf",
                           "Needs a real CUDA device: with the simulated RTX PRO 6000 it stops at engine start-up",
                           "('CUDA driver version is insufficient' → 'Device string must not be empty')",
                           "On a real GPU node the same image and manifest serve through the identical /v2 API"]):
        ax.text(98, 17.6-i*3.4, "•  "+l, fontsize=8.6, color=C["ink"], va="center")
    save(fig, "02-request-flow.jpg")

# ───────────────────────── 3. DEPLOYMENT STAGES ─────────────────────────
def stages():
    W, H = 200, 118
    fig, ax = canvas(W, H, "Deployment stages — from bare Ubuntu to a served, signed model",
                     "Each stage was verified before the next one started")
    S = [
     ("0  Cleanup", ["minikube profile + kicbase", "images removed (~9 GB)"], "gray"),
     ("1  Host prep", ["16→6 GB swap, inotify limits", "kind · cosign · syft · crane", "Python venv (kfp, mlflow)"], "gray"),
     ("2  kind cluster", ["1 control-plane + 2 workers", "memory caps via docker update", "local registry + mirror"], "blue"),
     ("3  Fake GPUs", ["run:ai fake-gpu-operator", "nodePool rtxpro6000 ×2, 96 GB", "→ nvidia.com/gpu: 2"], "red"),
     ("4  Platform", ["cert-manager · Istio (local chart)", "KServe v0.21 RawDeployment", "metrics-server"], "blue"),
     ("5  Storage + registry", ["SeaweedFS S3 (MinIO gone)", "buckets models + mlflow", "MLflow (OOM fix, 1.5 GiB)"], "amber"),
     ("6  Kubeflow Pipelines", ["2.18.3 standalone", "pinned to platform node", "seaweedfs PVC race fixed"], "purple"),
     ("7  Weights + keys", ["6.18 GB GGUF → S3 (streamed)", "tokenizer/config from BF16 repo", "cosign key pair + policy-ctrl"], "amber"),
     ("8  Build image", ["llama.cpp b11459 (UI off)", "crane append on 28 GB NVIDIA base", "no host unpack: disk-safe"], "teal"),
     ("9  Sign + enforce", ["cosign sign + SBOM attest", "ClusterImagePolicy on ns models", "unsigned image → denied ✔"], "teal"),
     ("10  Pre-pull", ["DaemonSet on GPU node", "28 GB unpack (5 GB free min)", "node discards compressed"], "gray"),
     ("11  KFP release run", ["download · verify · register", "deploy · smoke test", "MLflow v1 staging→production"], "purple"),
     ("12  GPU track (vLLM)", ["fix: disable_log_requests", "rebuild → re-sign → retry", "ends at CUDA init (expected)"], "red"),
     ("13  Re-release v2", ["pipeline re-run, new digest", "CPU pod scaled for disk", "both tracks on c78ffcea…"], "purple"),
     ("14  Verify", ["GPU 2/2 + 3rd pod Pending", "e2e answer ~2.5 s, streaming", "chat page 200 on LAN"], "green"),
    ]
    cols, bw, bh = 5, 34, 21
    xs = [4 + i*39.4 for i in range(cols)]
    ys = [86, 55, 24]
    pos = []
    for i, (t, l, c) in enumerate(S):
        r, k = divmod(i, cols)
        px = xs[k] if r % 2 == 0 else xs[cols-1-k]
        py = ys[r]
        box(ax, px, py, bw, bh, t, l, c, tsize=11, lsize=9, ty=1.2)
        pos.append((px, py, r))
    for i in range(len(S)-1):
        (x1, y1, r1), (x2, y2, r2) = pos[i], pos[i+1]
        if r1 == r2:
            if x2 > x1: arrow(ax, (x1+bw, y1+bh/2), (x2, y2+bh/2), "ink", lw=2.2)
            else: arrow(ax, (x1, y1+bh/2), (x2+bw, y2+bh/2), "ink", lw=2.2)
        else:
            arrow(ax, (x1+bw/2, y1), (x2+bw/2, y2+bh), "ink", lw=2.2)
    # pending
    box(ax, 4, 4, 192, 14, "Still to do (needs you)", None, "gray", dashed=True, tsize=11, ty=1.0)
    ax.text(6, 9.2, "15  Cloudflare tunnel: provide the domain + tunnel token → kubectl create secret cloudflared-token; apply serving/cloudflared.yaml; map bolt.<domain> → istio-ingress:80;",
            fontsize=9.2, color=C["ink"], va="center")
    ax.text(6, 6.2, "add a Cloudflare Access (email OTP) app so the endpoint is not public.      Operational note: run bolt-cpu and bolt-gpu one at a time (6 GB weights copy each, disk is ~94 % full).",
            fontsize=9.2, color=C["ink"], va="center")
    save(fig, "03-deployment-stages.jpg")


# ───────────────────────── 4. CLUSTER / PODS VIEW ─────────────────────────
from matplotlib.patches import RegularPolygon, Ellipse, Rectangle

def pod(ax, x, y, glyph, label, fc="gray", kind="pod", r=3.3, badge=None):
    f, e = C[fc], C[fc+"E"]
    if kind == "ds":
        ax.add_patch(RegularPolygon((x, y), 6, radius=r+1.0, orientation=0, fc="none", ec=e, lw=1.2, ls=(0, (2, 2))))
    ls = "--" if kind in ("ghost", "job") else "-"
    ax.add_patch(RegularPolygon((x, y), 6, radius=r, orientation=0, fc="white" if kind == "ghost" else f, ec=e, lw=1.8, ls=ls))
    ax.text(x, y, glyph, ha="center", va="center", fontsize=7.6 if len(glyph) > 3 else 8.6, fontweight="bold", color=C["ink"] if kind != "ghost" else C["mute"])
    ax.text(x, y-r-0.5-(1.0 if kind == "ds" else 0), label, ha="center", va="top", fontsize=6.9, color=C["ink"], linespacing=1.05)
    if badge:
        ax.add_patch(plt.Circle((x+r*0.85, y+r*0.75), 1.15, fc=C["tealE"], ec="white", lw=1.2, zorder=6))
        ax.text(x+r*0.85, y+r*0.75, badge, ha="center", va="center", fontsize=6.4, fontweight="bold", color="white", zorder=7)

def cluster_view():
    W, H = 200, 150
    fig, ax = canvas(W, H, "Inside the cluster — what runs on which node, and where each command ran",
                     "kind nodes are Docker containers · hexagon = pod · dashed ring = DaemonSet (one per node) · dashed = ephemeral / scaled to 0")
    # ── host lane
    frame(ax, 2, 122, 196, 19, "Your laptop shell — where every command was run", "tealE", lsize=10.5)
    chips = [(4, 30, "kind + helm", ["create cluster; helm install: cert-manager,", "Istio, fake-GPU operator, policy-controller"], "gray"),
             (36, 30, "kubectl apply -f", ["KServe, S3, MLflow, KFP kustomize,", "serving/*.yaml, ClusterImagePolicy"], "blue"),
             (68, 30, "docker build + crane", ["llama.cpp layer → crane append onto", "NVIDIA Triton base → push to registry"], "teal"),
             (100, 30, "kind-registry :5001", ["registry:2 container (172.18.0.5:5000)", "holds image + .sig + SBOM attestation"], "teal"),
             (132, 30, "cosign (key on host)", ["sign + attest by digest; the private", "key stays here, only cosign.pub is used"], "teal"),
             (164, 32, "KFP SDK (run.py)", ["submits 'bolt-release' through", "port-forward → ml-pipeline API :8888"], "purple")]
    for x, w, t, l, c in chips:
        box(ax, x, 123.4, w, 12.0, t, l, c, tsize=9, lsize=7.3, ty=0.8)
    arrow(ax, (98, 129.5), (100.3, 129.5), "tealE", lw=1.6, ms=9); arrow(ax, (132, 129.5), (130, 129.5), "tealE", lw=1.6, ms=9)
    # ── node frames
    NY, NH = 57, 62
    nodes = [(2, 38, "mlops-control-plane  (master)", "3 GB cap · runs the Kubernetes brain", "grayE"),
             (43, 62, "mlops-worker  [role=gpu]", "9 GB cap · 2 × fake RTX PRO 6000 (96 GB) → nvidia.com/gpu: 2", "redE"),
             (108, 90, "mlops-worker2  [role=platform]", "5 GB cap · Kubeflow, KServe, Istio, MLflow, S3 (nodeSelector role=platform)", "purpleE")]
    for x, w, t, sub, ec in nodes:
        ax.add_patch(FancyBboxPatch((x, NY), w, NH, boxstyle="round,pad=0,rounding_size=1.2", fc="#fcfcfd", ec=C[ec], lw=2.2))
        ax.text(x+1.2, NY+NH-1.0, t, fontsize=10, fontweight="bold", color=C[ec], va="top")
        ax.text(x+1.2, NY+NH-3.2, sub, fontsize=6.9, color=C["mute"], va="top")
        ax.add_patch(FancyBboxPatch((x+1, NY+1), w-2, 15.5, boxstyle="round,pad=0,rounding_size=0.8", fc="#f8fafc", ec=C[ec], lw=1.0, ls="--"))
    ax.text(3.3, NY+15.2, "DaemonSets", fontsize=7, color=C["mute"], fontweight="bold", va="top")
    ax.text(44.3, NY+15.2, "DaemonSets — the fake NVIDIA driver stack lives here", fontsize=7, color=C["redE"], fontweight="bold", va="top")
    ax.text(109.3, NY+15.2, "DaemonSets (no GPU daemons here)", fontsize=7, color=C["mute"], fontweight="bold", va="top")
    # arrows from lane
    arrow(ax, (14, 123.4), (14, 119.6), "blueE", lw=2.2)
    arrow(ax, (50, 123.4), (26, 119.6), "blueE", lw=2.0)
    arrow(ax, (115, 123.4), (95, 119.6), "tealE", lw=2.0)
    arrow(ax, (180, 123.4), (178, 119.6), "purpleE", lw=2.2)
    # ── master pods
    mp = [(10, 104, "API", "kube-\napiserver", "gray"), (28, 104, "etcd", "etcd", "gray"), (10, 93, "sch", "kube-\nscheduler", "gray"),
          (28, 93, "ctl", "controller-\nmanager", "gray"), (10, 82, "DNS", "coredns\n×2", "gray"), (28, 82, "PV", "local-path-\nprovisioner", "amber")]
    for x, y, g, l, c in mp: pod(ax, x, y, g, l, c)
    for x, g, l in [(10, "kp", "kube-proxy"), (22, "CNI", "kindnet"), (34, "—", "")]:
        if g != "—": pod(ax, x+1, NY+8, g, l, "gray", "ds", r=2.8)
    # ── gpu worker
    ax.add_patch(FancyBboxPatch((45, 91), 32, 20, boxstyle="round,pad=0,rounding_size=1", fc=C["green"], ec=C["greenE"], lw=2.0))
    ax.text(61, 109.8, "bolt-cpu-predictor (pod)", ha="center", va="top", fontsize=7.8, fontweight="bold")
    box(ax, 46, 93, 14, 11.5, "init", ["storage-", "initializer", "S3 → disk"], "amber", tsize=6.8, lsize=6.2, ty=0.5, r=0.6, lw=1.2)
    box(ax, 62, 93, 14, 11.5, "main", ["Triton :8080", "+ llama-", "server"], "green", tsize=6.8, lsize=6.2, ty=0.5, r=0.6, lw=1.2)
    arrow(ax, (60.2, 98.5), (61.8, 98.5), "ink", lw=1.4, ms=8)
    pod(ax, 90, 103, "GPU", "bolt-gpu-predictor\n(0 replicas, vLLM)", "amber", "ghost")
    pod(ax, 51, 82, "mtr", "metrics-\nserver", "gray"); pod(ax, 66, 82, "stat", "gpu status-\nupdater", "red"); pod(ax, 81, 82, "kwok", "kwok gpu\nplugin", "red"); pod(ax, 96, 82, "S", "storage-init\n→ emptyDir", "amber", "job")
    for i, (g, l, c) in enumerate([("drv", "fake NVIDIA\ndevice-plugin", "red"), ("dcg", "dcgm-\nexporter", "red"), ("pre", "triton-\nprepuller", "gray"), ("kp", "kube-\nproxy", "gray"), ("CNI", "kindnet", "gray")]):
        pod(ax, 50+i*12.2, NY+8, g, l, c, "ds", r=2.8)
    # ── platform worker
    gx = lambda x, y, w, h, t, ec: (ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.8", fc="none", ec=C[ec], lw=1.3, ls="-")), ax.text(x+0.9, y+h-0.6, t, fontsize=7.2, fontweight="bold", color=C[ec], va="top"))
    gx(109.5, 87.0, 56, 26.5, "Kubeflow Pipelines  (ns kubeflow)", "purpleE")
    kfp = [(116, 106, "API", "ml-pipeline\nAPI", "purple"), (128, 106, "UI", "ml-pipeline\nUI", "purple"), (140, 106, "Argo", "workflow-\ncontroller", "purple"), (152, 106, "SQL", "mysql", "purple"),
           (116, 94.3, "mlmd", "metadata\ngrpc+envoy", "purple"), (128, 94.3, "ag", "agents ×3\n(persist/sched/..)", "purple"), (140, 94.3, "S3", "KFP own\nseaweedfs", "amber"),
           (152, 94.3, "step", "step pods:\nverify-image", "purple")]
    for x, y, g, l, c in kfp:
        pod(ax, x, y, g, l, c, "job" if g == "step" else "pod", badge="K" if g == "step" else None)
    gx(109.5, 74.4, 56, 11.8, "Storage + model registry  (ns mlops)", "amberE")
    for x, g, l, c in [(116, "S3", "s3\nSeaweedFS", "amber"), (128, "PVC", "PVC s3-data\n25 Gi", "amber"), (140, "ML", "mlflow\nregistry", "green"), (152, "top", "topology-\nserver", "red")]:
        pod(ax, x, 80.6, g, l, c, "pod", r=2.4)
    gx(167, 74.5, 30.5, 39, "Mesh · serving · policy", "blueE")
    for i, (g, l, c, b) in enumerate([("ist", "istiod", "blue", None), ("gw", "istio-ingress\n(NodePort 30080)", "blue", None), ("KS", "KServe\ncontroller", "blue", None),
                                       ("cm", "cert-manager\n×3", "blue", None), ("pol", "policy-\ncontroller", "red", "K"), ("ui", "chat-ui\n(nginx)", "green", None)]):
        pod(ax, 174+(i % 2)*16, 105-(i//2)*11, g, l, c, "pod", r=3.0, badge=b)
    for i, (g, l) in enumerate([("kp", "kube-proxy"), ("CNI", "kindnet")]):
        pod(ax, 116+i*12, NY+8, g, l, "gray", "ds", r=2.8)
    ax.text(134, NY+9.5, "dcgm-exporter-kwok and topology-server run as ordinary pods", fontsize=6.6, color=C["mute"], va="center")
    ax.text(134, NY+5.0, "teal K badge = runs cosign verify with cosign.pub", fontsize=6.8, color=C["tealE"], va="center", fontweight="bold")
    # ── bottom left: bucket mount
    frame(ax, 2, 2, 118, 52, "How the bucket reaches the model  (pod bolt-cpu-predictor, ns models)", "amberE", lsize=10)
    # s3
    ax.add_patch(Rectangle((5, 14), 20, 24, fc=C["amber"], ec=C["amberE"], lw=1.8))
    ax.add_patch(Ellipse((15, 38), 20, 5, fc=C["amber"], ec=C["amberE"], lw=1.8)); ax.add_patch(Ellipse((15, 14), 20, 5, fc=C["amber"], ec=C["amberE"], lw=1.8))
    ax.text(15, 28.5, "SeaweedFS\nS3 API", ha="center", va="center", fontsize=8, fontweight="bold")
    ax.text(15, 22, "bucket 'models'\nPVC s3-data", ha="center", va="center", fontsize=6.6)
    ax.text(15, 9.5, "…/nemotron-3.5-bolt-e4b-4gb/\n<rev>/  *.gguf  +  hf/", ha="center", va="top", fontsize=6.3, color=C["ink"])
    box(ax, 30, 5, 88, 40, None, [], "green", r=1)
    ax.text(32, 43.8, "pod bolt-cpu-predictor   (one pod, two stages, one shared volume)", fontsize=7.8, fontweight="bold", va="top")
    box(ax, 32, 17, 25, 22, "init container", ["storage-initializer", "(kserve image)", "creds: Secret", "s3-kserve via SA", "bolt-sa", "endpoint:", "s3.mlops.svc:8333"], "amber", tsize=7.6, lsize=6.4, ty=0.8, r=0.8)
    ax.add_patch(Rectangle((62, 20), 20, 17, fc="#fff7d6", ec=C["amberE"], lw=1.8, ls="--"))
    ax.text(72, 33.7, "emptyDir volume", ha="center", fontsize=7.4, fontweight="bold"); ax.text(72, 30.3, "kserve-provision-\nlocation", ha="center", va="top", fontsize=6.3)
    ax.text(72, 24, "6.2 GB (node disk)", ha="center", fontsize=6.4, color=C["mute"])
    box(ax, 88, 17, 28, 22, "kserve-container", ["Triton 2.75 (:8080)", "model 'bolt' →", "llama-server", "-m /mnt/models/", "…Q4_K_M.gguf", "requests nvidia.com/", "gpu: 1 (fake)"], "green", tsize=7.6, lsize=6.4, ty=0.8, r=0.8)
    arrow(ax, (25, 28), (32, 28), "amberE", lw=2.2); num(ax, 28.5, 31.5, 1, "amberE")
    arrow(ax, (57, 28), (62, 28), "amberE", lw=2.2); num(ax, 59.5, 31.5, 2, "amberE")
    arrow(ax, (82, 28), (88, 28), "greenE", lw=2.2); num(ax, 85, 31.5, 3, "greenE")
    ax.text(32, 14.2, "①  init container downloads s3://models/<rev> (21 s)     ②  files land in the emptyDir     ③  mounted at /mnt/models", fontsize=6.4, va="top")
    ax.text(32, 11.2, "Image: 172.18.0.5:5000/bolt-triton@sha256:c78ffcea… — policy-controller checks its cosign signature at admission", fontsize=6.4, va="top", color=C["tealE"], fontweight="bold")
    ax.text(32, 8.2, "Not a PVC mount: each pod gets its own copy, so only one serving pod fits on this disk at a time.", fontsize=6.4, va="top", color=C["redE"])
    # ── bottom right: manifest map
    frame(ax, 123, 2, 75, 52, "Which file created what", "blueE", lsize=10)
    rows = [("gpu/fake-gpu-values.yaml  (helm)", "fake-GPU DaemonSets + 2 GPUs"), ("platform/kserve*.yaml", "KServe CRDs + controller"),
            ("platform/s3.yaml · mlflow.yaml", "S3 store (PVC) + MLflow"), ("vendor KFP kustomize", "Kubeflow Pipelines stack"),
            ("serving/00-models-base · rbac", "S3 Secret, SA bolt-sa, Role"), ("serving/policy.rendered.yaml", "ClusterImagePolicy (cosign.pub)"),
            ("serving/isvc-cpu.template  (KFP deploy)", "ServingRuntime + bolt-cpu ISVC"), ("serving/gateway · chat-ui · prepuller", "routes · chat page · image pre-pull")]
    for i, (a, b) in enumerate(rows):
        yy = 47.2-i*5.3
        ax.text(124.5, yy, a, fontsize=7.4, fontweight="bold", va="center", color=C["ink"])
        ax.text(124.5, yy-2.2, "→ "+b, fontsize=7.1, va="center", color=C["mute"])
    save(fig, "04-cluster-pods-view.jpg")

architecture(); request_flow(); stages(); cluster_view()
print("ok")
