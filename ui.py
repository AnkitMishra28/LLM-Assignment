import streamlit as st
import subprocess
import os
import json
from datetime import datetime
from pathlib import Path

# Constants
BLUEPRINT_CODE_TEMPLATE = '''use scrypto::prelude::*;

#[blueprint]
mod hello_world {
    struct HelloWorld;

    impl HelloWorld {
        pub fn hello() -> String {
            "Hello, Radix!".to_string()
        }
    }
}'''

OUTPUT_DIR = Path("output/llm_blueprint")
RESULTS_FILE = Path("results.json")

def write_files(code: str) -> None:
    """Set up the project structure with the generated code."""
    os.makedirs(OUTPUT_DIR / "src", exist_ok=True)
    
    # Write source code
    with open(OUTPUT_DIR / "src" / "lib.rs", "w") as f:
        f.write(code)

    # Write Cargo.toml
    cargo_toml = '''[package]
name = "llm_blueprint"
version = "0.1.0"
edition = "2021"

[dependencies]
scrypto = "1.3.0"'''

    with open(OUTPUT_DIR / "Cargo.toml", "w") as f:
        f.write(cargo_toml)

def run_tests() -> tuple[bool, str]:
    """Run cargo test and return results."""
    try:
        result = subprocess.run(
            ["cargo", "test"],
            cwd=OUTPUT_DIR,
            capture_output=True,
            text=True,
            timeout=120
        )
        return result.returncode == 0, result.stdout + "\n" + result.stderr
    except Exception as e:
        return False, str(e)

def save_results(success: bool, test_log: str) -> None:
    """Save test results to results.json."""
    result_data = {
        "blueprints_tested": 1,
        "pass_count": 1 if success else 0,
        "retry_count": 0,
        "timestamp": datetime.now().isoformat(),
        "test_log": test_log[-1000:]  # Last 1000 chars
    }
    
    with open(RESULTS_FILE, "w") as f:
        json.dump(result_data, f, indent=2)

def main():
    # Page configuration
    st.set_page_config(
        page_title="Scrypto Blueprint Generator",
        page_icon="🦀"
    )

    st.title("Scrypto Blueprint Generator")
    st.write("View the blueprint code and run tests to verify functionality.")

    # Display code
    st.text_area("Blueprint Code", BLUEPRINT_CODE_TEMPLATE, height=300)

    # Test button
    if st.button("Run Tests"):
        with st.spinner("Setting up project..."):
            write_files(BLUEPRINT_CODE_TEMPLATE)
        
        with st.spinner("Running tests..."):
            try:
                success, test_log = run_tests()
                save_results(success, test_log)

                if success:
                    st.success("✅ Tests passed!")
                else:
                    st.error("❌ Tests failed")
                
                st.text_area("Test Output", test_log, height=200)

            except Exception as e:
                st.error(f"Error running tests: {e}")
                st.text_area("Error Details", str(e), height=100)

if __name__ == "__main__":
    main()
