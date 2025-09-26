#!/usr/bin/env python3
"""
py-mcp-call Quick Start Script
Out-of-the-box testing and demonstration
"""

import sys
import os
import json

def print_banner():
    """Print welcome banner"""
    print("=" * 60)
    print("PY-MCP-CALL OUT-OF-THE-BOX PACKAGE")
    print("=" * 60)
    print()
    print("A powerful Python package for interacting with Model Context Protocol (MCP) services")
    print()
    print("Key Features:")
    print("  * Support for all MCP services in npm ecosystem")
    print("  * Simple and Pythonic API")
    print("  * Complete tool calling, resource access, prompts support")
    print("  * Built-in error handling and retry mechanism")
    print()

def check_environment():
    """Check environment configuration"""
    print("Checking environment configuration...")

    # Check Python version
    python_version = sys.version_info
    if python_version >= (3, 7):
        print(f"  [OK] Python Version: {python_version.major}.{python_version.minor}.{python_version.micro}")
    else:
        print(f"  [ERROR] Python Version too low: {python_version.major}.{python_version.minor}")
        return False

    # Check Node.js and npm
    try:
        import subprocess
        result = subprocess.run(['node', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"  [OK] Node.js: {result.stdout.strip()}")
        else:
            print("  [WARNING] Node.js not found, some features may be limited")
    except:
        print("  [WARNING] Node.js not found, some features may be limited")

    try:
        result = subprocess.run(['npm', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"  [OK] npm: {result.stdout.strip()}")
        else:
            print("  [WARNING] npm not found, some features may be limited")
    except:
        print("  [WARNING] npm not found, some features may be limited")

    # Check dependencies
    try:
        import requests
        print("  [OK] Core dependencies installed")
    except ImportError:
        print("  [ERROR] Missing core dependencies, please run: pip install -r requirements.txt")
        return False

    print()
    return True

def test_basic_functionality():
    """Test basic functionality"""
    print("Testing basic functionality...")

    try:
        # Import core module
        from py_mcp_call import load_config_manager
        print("  [OK] Core module import successful")

        # Check configuration files
        config_files = [
            "config_template.json",
            "config_basic.json",
            "my_config.json"
        ]

        available_config = None
        for config_file in config_files:
            if os.path.exists(config_file):
                available_config = config_file
                print(f"  [OK] Configuration file found: {config_file}")
                break

        if not available_config:
            print("  [WARNING] No configuration file found, will use test mode")
            return True

        # Try to load configuration
        try:
            manager = load_config_manager(available_config)
            services = manager.list_services()
            print(f"  [OK] Successfully loaded {len(services)} services: {services}")

            # Test service call
            if "filesystem" in services:
                result = manager.call_service("filesystem", "tools/call", {
                    "name": "list_directory",
                    "arguments": {"path": "."}
                })
                print("  [OK] File system service test successful")

        except Exception as e:
            print(f"  [WARNING] Service test failed: {e}")
            print("  Note: This may be due to missing Node.js environment or service configuration")

        return True

    except ImportError as e:
        print(f"  [ERROR] Module import failed: {e}")
        return False
    except Exception as e:
        print(f"  [ERROR] Test failed: {e}")
        return False

def show_available_examples():
    """Show available examples"""
    print("\nAvailable Examples and Tests:")

    examples = [
        ("test_final.py", "Complete functionality test"),
        ("test_filesystem.py", "File system service specific test"),
        ("examples/create_simple_test.py", "Create simple test file"),
        ("examples/create_chinese_test.py", "Create Chinese test file"),
        ("examples/create_chinese_via_mcp.py", "Create Chinese file via MCP service"),
    ]

    for script, description in examples:
        if os.path.exists(script):
            print(f"  [FILE] {script:<35} - {description}")
        else:
            print(f"  [MISSING] {script:<35} - File does not exist")

def show_configuration_help():
    """Show configuration help"""
    print("\nConfiguration Instructions:")
    print("1. Copy configuration template: cp config_template.json my_config.json")
    print("2. Modify configuration file as needed")
    print("3. Ensure path settings are correct")
    print()
    print("Key settings in configuration file:")
    print("  * command: Full path to npx command")
    print("  * args: npm package name and parameters")
    print("  * timeout: Timeout in seconds")
    print("  * autoApprove: List of auto-approved permissions")

def show_next_steps():
    """Show next steps"""
    print("\nRecommended Next Steps:")
    print("1. Run basic test: python test_final.py")
    print("2. Try file operations: python examples/create_simple_test.py")
    print("3. Read detailed documentation: README.md")
    print("4. View usage guide: GUIDE.md")
    print("5. Configure other MCP services as needed")

def main():
    """Main function"""
    print_banner()

    # Check environment
    if not check_environment():
        print("\nEnvironment check failed, please resolve the issues above first")
        return

    # Test basic functionality
    if not test_basic_functionality():
        print("\nBasic functionality test failed")
        return

    # Show information
    show_available_examples()
    show_configuration_help()
    show_next_steps()

    print("\n" + "=" * 60)
    print("PY-MCP-CALL ENVIRONMENT READY!")
    print("You can start using MCP services now")
    print("=" * 60)

if __name__ == "__main__":
    main()