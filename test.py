#!/usr/bin/env python3
"""
Test script to verify the data cleaning pipeline works correctly
"""

import pandas as pd
import json
import sys
import os

# Add the current directory to the path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)
sys.path.append(os.path.join(current_dir, 'pipeline'))

from pipeline import DataCleaningPipeline

def create_test_data():
    """Create a test CSV file with various data issues"""
    data = {
        'name': ['John Doe', 'Jane Smith', 'Bob Johnson', 'Alice Brown', 'John Doe', 'Mike Wilson', None, 'Sarah Davis', 'Tom Anderson', 'Lisa Garcia'],
        'age': [25, None, 30, 28, 25, 35, 22, None, 40, 32],
        'city': ['New York', 'London', 'Paris', 'Tokyo', 'New York', 'Berlin', 'Sydney', 'Toronto', 'Moscow', 'Rome'],
        'salary': [50000, 60000, None, 55000, 50000, 70000, 45000, 65000, None, 58000],
        'department': ['IT', 'HR', 'Finance', 'Marketing', 'IT', None, 'IT', 'HR', 'Finance', 'Marketing'],
        'experience': [2.5, 5.0, 7.2, 3.1, 2.5, 10.5, 1.0, 6.8, 15.0, 4.2]
    }
    
    df = pd.DataFrame(data)
    test_file = 'test_data.csv'
    df.to_csv(test_file, index=False)
    print(f"✅ Created test file: {test_file}")
    return test_file

def test_individual_operations():
    """Test each operation individually"""
    test_file = create_test_data()
    pipeline = DataCleaningPipeline()
    
    print("\n" + "="*50)
    print("TESTING INDIVIDUAL OPERATIONS")
    print("="*50)
    
    # Test 1: Missing Values
    print("\n1. Testing Missing Values Operation...")
    operations = {
        "missing_values": {
            "enabled": True,
            "strategy": "drop_rows",
            "threshold": 0.5
        }
    }
    
    result = pipeline.run_pipeline(test_file, operations, 'test_missing_values.csv')
    if result["status"] == "success":
        print("✅ Missing values operation: PASSED")
    else:
        print("❌ Missing values operation: FAILED")
        print(f"   Errors: {result.get('errors', [])}")
    
    # Test 2: Duplicates
    print("\n2. Testing Duplicates Operation...")
    operations = {
        "duplicates": {
            "enabled": True
        }
    }
    
    result = pipeline.run_pipeline(test_file, operations, 'test_duplicates.csv')
    if result["status"] == "success":
        print("✅ Duplicates operation: PASSED")
    else:
        print("❌ Duplicates operation: FAILED")
        print(f"   Errors: {result.get('errors', [])}")
    
    # Test 3: Encoding
    print("\n3. Testing Encoding Operation...")
    operations = {
        "encoding": {
            "enabled": True,
            "method": "label"
        }
    }
    
    result = pipeline.run_pipeline(test_file, operations, 'test_encoding.csv')
    if result["status"] == "success":
        print("✅ Encoding operation: PASSED")
    else:
        print("❌ Encoding operation: FAILED")
        print(f"   Errors: {result.get('errors', [])}")
    
    # Test 4: Typo Fix
    print("\n4. Testing Typo Fix Operation...")
    operations = {
        "typo_fix": {
            "enabled": True,
            "method": "common_typos",
            "similarity_threshold": 80
        }
    }
    
    result = pipeline.run_pipeline(test_file, operations, 'test_typo_fix.csv')
    if result["status"] == "success":
        print("✅ Typo fix operation: PASSED")
    else:
        print("❌ Typo fix operation: FAILED")
        print(f"   Errors: {result.get('errors', [])}")
    
    # Test 5: Normalization
    print("\n5. Testing Normalization Operation...")
    operations = {
        "normalization": {
            "enabled": True,
            "method": "standard"
        }
    }
    
    result = pipeline.run_pipeline(test_file, operations, 'test_normalization.csv')
    if result["status"] == "success":
        print("✅ Normalization operation: PASSED")
    else:
        print("❌ Normalization operation: FAILED")
        print(f"   Errors: {result.get('errors', [])}")

def test_combined_operations():
    """Test multiple operations together"""
    test_file = create_test_data()
    pipeline = DataCleaningPipeline()
    
    print("\n" + "="*50)
    print("TESTING COMBINED OPERATIONS")
    print("="*50)
    
    operations = {
        "missing_values": {
            "enabled": True,
            "strategy": "fill_mean",
            "threshold": 0.5
        },
        "duplicates": {
            "enabled": True
        },
        "encoding": {
            "enabled": True,
            "method": "label"
        },
        "typo_fix": {
            "enabled": True,
            "method": "common_typos"
        },
        "normalization": {
            "enabled": True,
            "method": "standard"
        }
    }
    
    result = pipeline.run_pipeline(test_file, operations, 'test_combined.csv')
    if result["status"] == "success":
        print("✅ Combined operations: PASSED")
        print(f"   Final shape: {result['final_data_shape']}")
        
        # Show operation results
        for op_result in result["operations"]:
            op_name = list(op_result.keys())[0]
            op_status = op_result[op_name]["status"]
            status_icon = "✅" if op_status == "success" else "❌"
            print(f"   {status_icon} {op_name}: {op_status}")
    else:
        print("❌ Combined operations: FAILED")
        print(f"   Errors: {result.get('errors', [])}")

def test_dataset_info():
    """Test dataset info functionality"""
    test_file = create_test_data()
    pipeline = DataCleaningPipeline()
    
    print("\n" + "="*50)
    print("TESTING DATASET INFO")
    print("="*50)
    
    info = pipeline.get_dataset_info(test_file)
    if info["status"] == "success":
        print("✅ Dataset info: PASSED")
        dataset_info = info["info"]
        print(f"   Shape: {dataset_info['shape']}")
        print(f"   Columns: {dataset_info['columns']}")
        print(f"   Missing values: {sum(dataset_info['missing_values'].values())}")
        print(f"   Duplicates: {dataset_info['duplicates']}")
    else:
        print("❌ Dataset info: FAILED")
        print(f"   Error: {info.get('message', 'Unknown error')}")

def cleanup_test_files():
    """Clean up test files"""
    test_files = [
        'test_data.csv', 'test_missing_values.csv', 'test_duplicates.csv',
        'test_encoding.csv', 'test_typo_fix.csv', 'test_normalization.csv',
        'test_combined.csv'
    ]
    
    for file in test_files:
        try:
            if os.path.exists(file):
                os.remove(file)
        except Exception as e:
            print(f"Warning: Could not remove {file}: {e}")

if __name__ == "__main__":
    print("🧪 STARTING DATA CLEANING PIPELINE TESTS")
    print("="*60)
    
    try:
        # Test dataset info
        test_dataset_info()
        
        # Test individual operations
        test_individual_operations()
        
        # Test combined operations
        test_combined_operations()
        
        print("\n" + "="*60)
        print("🎉 ALL TESTS COMPLETED!")
        print("="*60)
        
    except Exception as e:
        print(f"\n❌ Test suite failed with error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # Clean up test files
        print("\n🧹 Cleaning up test files...")
        cleanup_test_files()
        print("✅ Cleanup complete!")