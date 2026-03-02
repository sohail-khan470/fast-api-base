#!/usr/bin/env python3
"""Test script to verify router imports are working"""
import sys
import os

# Add the project root to the Python path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))


def test_router_imports():
    """Test importing all routers to check for errors"""
    print("Testing router imports...")

    try:
        print("\n1. Testing main API router import...")
        from app.api.v1.router import router as v1_routes

        print("✓ Main API router imported successfully")

        print(f"   - Router has {len(v1_routes.routes)} routes registered")

        print("\n2. Testing job postings router import...")
        from app.modules.job_postings.router import router as job_postings_router

        print("✓ Job postings router imported successfully")

        print(f"   - Job postings router has {len(job_postings_router.routes)} routes")

        print("\n3. Checking if job postings router is included...")
        job_postings_found = False
        for route in v1_routes.routes:
            if hasattr(route, "path") and "/job-postings" in route.path:
                job_postings_found = True
                break

        if job_postings_found:
            print("✓ Job postings routes found in main API router")
        else:
            print("✗ Job postings routes NOT found in main API router")

        print("\nAll tests completed successfully!")
        return True

    except Exception as e:
        print(f"✗ Error: {type(e).__name__}: {e}")
        import traceback

        print(f"\nStack trace:\n{traceback.format_exc()}")
        return False


if __name__ == "__main__":
    print("Recruitment Backend API Router Import Test")
    print("=" * 50)

    success = test_router_imports()

    if not success:
        sys.exit(1)
