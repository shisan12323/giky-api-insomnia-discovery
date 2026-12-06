from hashlib import sha256
from pathlib import Path
import subprocess
import sys
from threading import Thread

from fixture import bind, Fixture


binary = sys.argv[1]
collection = Path(__file__).with_name("giky-mcp.insomnia.yaml")
for mode in ("stateful", "stateless"):
    with bind(mode, 0) as server:
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            process = subprocess.run([
                binary, "run", "collection", "Giky API MCP discovery",
                "--workingDir", str(collection), "--ci", "--requestTimeout", "3000",
                "--env-var", f"mcp_url=http://127.0.0.1:{server.server_port}/mcp",
            ], timeout=30, capture_output=True, text=True)
            print(process.stdout, flush=True)
            if process.stderr:
                print(process.stderr, flush=True)
            assert process.returncode == 0, process.returncode
            assert "MCP initialize returns a negotiated version and tools capability" in process.stdout
            assert "Tool discovery returns public list_models and get_model input schemas" in process.stdout
            session = Fixture.session if mode == "stateful" else None
            assert server.observed == [
                ("initialize", None, None),
                ("notifications/initialized", session, Fixture.protocol),
                ("tools/list", session, Fixture.protocol),
            ], server.observed
        finally:
            server.shutdown()
            worker.join()

print(f"Native Inso verified both MCP discovery transport fixtures: {sha256(collection.read_bytes()).hexdigest()}")
