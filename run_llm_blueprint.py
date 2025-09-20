import os
import subprocess
import json
from datetime import datetime
from typing import Tuple

class ScryptoAutomation:
    def __init__(self):
        self.output_dir = "output/llm_blueprint"
        self.src_dir = os.path.join(self.output_dir, "src")
        self.results_file = "results.json"
        self.retry_count = 0
OUTPUT_DIR = "output/llm_blueprint"
SRC_DIR = os.path.join(OUTPUT_DIR, "src")
RESULTS_FILE = "results.json"

# Simulated LLM response (replace with real LLM call in production)

BLUEPRINT_CODE = '''
use scrypto::prelude::*;

#[blueprint]
mod hello_world {
    struct HelloWorld;

    impl HelloWorld {
        pub fn hello() -> String {
            "Hello, Radix!".to_string()
        }
    }
}
'''

CARGO_TOML = '''
[package]
name = "llm_blueprint"
version = "0.1.0"
edition = "2021"

[dependencies]
scrypto = "1.3.0"
'''

def write_files():
    os.makedirs(SRC_DIR, exist_ok=True)
    os.makedirs(os.path.join(OUTPUT_DIR, "tests"), exist_ok=True)
    with open(os.path.join(SRC_DIR, "lib.rs"), "w") as f:
        f.write(BLUEPRINT_CODE)
    with open(os.path.join(OUTPUT_DIR, "Cargo.toml"), "w") as f:
        f.write(CARGO_TOML)
    with open(os.path.join(OUTPUT_DIR, "tests", "hello.rs"), "w") as f:
        f.write('''use llm_blueprint::hello_world::HelloWorld;\n\n#[test]\nfn test_hello() {\n    assert_eq!(HelloWorld::hello(), "Hello, Radix!");\n}\n''')

def run_tests():
    try:
        result = subprocess.run([
            "cargo", "test"
        ], cwd=OUTPUT_DIR, capture_output=True, text=True, timeout=120)
        return result.returncode == 0, result.stdout + "\n" + result.stderr
    except Exception as e:
        return False, str(e)

def main():
    write_files()
    pass_count = 0
    retry_count = 0
    test_passed, test_log = run_tests()
    if not test_passed:
        retry_count += 1
        # Simulate retry: in real use, send error back to LLM and get new code
        test_passed, test_log = run_tests()
    if test_passed:
        pass_count = 1
    results = {
        "blueprints_tested": 1,
        "pass_count": pass_count,
        "retry_count": retry_count,
        "timestamp": datetime.now().isoformat(),
        "test_log": test_log[-1000:]  # last 1000 chars
    }
    with open(RESULTS_FILE, "w") as f:
        json.dump(results, f, indent=2)
    print(f"Test {'passed' if test_passed else 'failed'}; see results.json for details.")
    print("\n--- Test Log (tail) ---\n" + test_log[-1000:])

if __name__ == "__main__":
    main()
