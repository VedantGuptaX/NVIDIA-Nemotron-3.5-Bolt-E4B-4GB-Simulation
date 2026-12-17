import sys, warnings, kfp; warnings.filterwarnings("ignore")
c = kfp.Client(host="http://localhost:18888"); r = c.get_run(sys.argv[1])
print("RUN:", r.state)
for t in (r.run_details.task_details or []): print(f"  {t.display_name:<22} {t.state}")
