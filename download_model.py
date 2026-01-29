#!/usr/bin/env python3
"""
Helper script to manually download the FastEmbed model.
Run this on a network without SSL interception (home WiFi, mobile hotspot, etc.)
"""

import os
import sys

# Disable SSL verification for this download session
os.environ["CURL_CA_BUNDLE"] = ""
os.environ["SSL_CERT_FILE"] = ""

try:
    from fastembed import TextEmbedding
    
    print("Attempting to download FastEmbed model...")
    print("This will download ~100MB of data.")
    print("=" * 50)
    
    # This will trigger the download
    model = TextEmbedding()
    
    print("\n✅ SUCCESS! Model downloaded successfully.")
    print(f"Model name: {model.model_name}")
    print(f"Model is cached locally and ready to use.")
    print("\nYou can now restart your FastAPI server and embeddings will work!")
    
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    print("\nThis script needs to be run on a network without SSL interception.")
    print("Try running it from:")
    print("  - Home WiFi")
    print("  - Mobile hotspot")
    print("  - Public WiFi without corporate filtering")
    sys.exit(1)
