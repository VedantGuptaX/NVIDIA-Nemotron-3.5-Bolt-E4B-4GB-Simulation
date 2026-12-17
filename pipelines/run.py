import sys, time, warnings, pathlib, kfp
warnings.filterwarnings("ignore")
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from bolt_release import bolt_release
root = pathlib.Path(__file__).resolve().parent.parent
reg = (root / "signing/registry-ip.txt").read_text().strip()
dig = (root / "signing/last-digest.txt").read_text().split()[-1]
args = dict(image_ref=f"{reg}:5000/bolt-triton@{dig}", cosign_pub=(root / "signing/cosign.pub").read_text(),
            template=(root / "serving/isvc-cpu.template.yaml").read_text())
c = kfp.Client(host="http://localhost:18888")
run = c.create_run_from_pipeline_func(bolt_release, arguments=args, run_name="bolt-release", experiment_name="nemotron-bolt", enable_caching=False)
print("run id", run.run_id, flush=True)
