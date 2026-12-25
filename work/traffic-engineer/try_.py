import subprocess, json, sys
def sim(**k): return json.loads(subprocess.run(["node", "traffic.js"] + [f"{a}={b}" for a, b in k.items()], capture_output=True, text=True).stdout)
if __name__ == "__main__":
    a = dict(x.split("=") for x in sys.argv[1:]); r = sim(**a); L = r.pop("legs"); H = r.pop("hubs"); print(json.dumps(r)); L.sort(key=lambda x: -max(x[5], x[8])); [print(x) for x in L[:5]]
