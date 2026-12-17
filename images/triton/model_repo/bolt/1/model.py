import glob, json, os, subprocess, threading, time, urllib.request
import numpy as np
import triton_python_backend_utils as pb_utils

PORT = int(os.environ.get("BOLT_LLAMA_PORT", "8081"))
BASE = f"http://127.0.0.1:{PORT}"


class TritonPythonModel:
    def initialize(self, args):
        weights = os.environ.get("BOLT_WEIGHTS_DIR", "/mnt/models")
        ggufs = [f for f in glob.glob(f"{weights}/**/*.gguf", recursive=True) if "mmproj" not in f.lower()]
        if not ggufs:
            raise pb_utils.TritonModelException(f"no .gguf found under {weights}")
        cmd = [
            "/opt/bolt/bin/llama-server", "-m", sorted(ggufs)[0], "--alias", "nemotron-bolt",
            "--host", "127.0.0.1", "--port", str(PORT),
            "-c", os.environ.get("BOLT_CTX", "8192"), "-t", os.environ.get("BOLT_THREADS", "6"),
            "-np", "1", "--jinja", "--reasoning-budget", os.environ.get("BOLT_REASONING_BUDGET", "0"),
        ]
        self.proc = subprocess.Popen(cmd)
        deadline = time.time() + int(os.environ.get("BOLT_STARTUP_TIMEOUT", "900"))
        while time.time() < deadline:
            if self.proc.poll() is not None:
                raise pb_utils.TritonModelException(f"llama-server exited rc={self.proc.returncode}")
            try:
                with urllib.request.urlopen(f"{BASE}/health", timeout=2) as r:
                    if r.status == 200:
                        return
            except Exception:
                time.sleep(2)
        raise pb_utils.TritonModelException("llama-server did not become healthy in time")

    def _chat(self, text, params, stream):
        body = {
            "model": "nemotron-bolt", "stream": stream,
            "messages": [{"role": "user", "content": text}],
            "max_tokens": int(params.get("max_tokens", 256)),
            "temperature": float(params.get("temperature", 1.0)),
            "top_p": float(params.get("top_p", 0.95)),
            "chat_template_kwargs": {"conversational_mode": True, "enable_thinking": False},
        }
        req = urllib.request.Request(f"{BASE}/v1/chat/completions", json.dumps(body).encode(),
                                     {"Content-Type": "application/json"})
        return urllib.request.urlopen(req, timeout=600)

    @staticmethod
    def _resp(text):
        return pb_utils.InferenceResponse(output_tensors=[
            pb_utils.Tensor("text_output", np.array([text.encode()], dtype=np.object_))])

    def _run(self, request):
        sender = request.get_response_sender()
        try:
            text = pb_utils.get_input_tensor_by_name(request, "text_input").as_numpy()[0].decode()
            t = pb_utils.get_input_tensor_by_name(request, "stream")
            stream = bool(t.as_numpy()[0]) if t is not None else False
            p = pb_utils.get_input_tensor_by_name(request, "sampling_parameters")
            params = json.loads(p.as_numpy()[0].decode()) if p is not None else {}
            # Triton's JSON/generate layer may pass parameters as strings; tolerate both.
            r = self._chat(text, params, stream)
            if stream:
                for line in r:
                    line = line.decode().strip()
                    if not line.startswith("data:") or line.endswith("[DONE]"):
                        continue
                    delta = json.loads(line[5:])["choices"][0]["delta"].get("content")
                    if delta:
                        sender.send(self._resp(delta))
                sender.send(flags=pb_utils.TRITONSERVER_RESPONSE_COMPLETE_FINAL)
            else:
                out = json.loads(r.read())["choices"][0]["message"].get("content") or ""
                sender.send(self._resp(out), flags=pb_utils.TRITONSERVER_RESPONSE_COMPLETE_FINAL)
        except Exception as e:  # report to client instead of killing the backend
            sender.send(pb_utils.InferenceResponse(error=pb_utils.TritonError(str(e))),
                        flags=pb_utils.TRITONSERVER_RESPONSE_COMPLETE_FINAL)

    def execute(self, requests):
        for r in requests:
            threading.Thread(target=self._run, args=(r,), daemon=True).start()
        return None

    def finalize(self):
        if getattr(self, "proc", None):
            self.proc.terminate()
