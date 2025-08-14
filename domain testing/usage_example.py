#!/usr/bin/env python3
"""
Prisma to Domain Converter - Usage Examples
============================================

यह file दिखाती है कि कैसे use करें convert_prisma_to_domain.py को
"""

from convert_prisma_to_domain import (
    parse_prisma_models, 
    convert_multiple_prisma_files,
    analyze_prisma_schema
)

def example_1_single_file():
    """
    Example 1: Single Prisma file convert करना
    """
    print("🔄 Example 1: Single File Conversion")
    
    # File analyze करें पहले
    analyze_prisma_schema('Purchase Management.prisma')
    
    # Convert करें
    with open('Purchase Management.prisma', 'r', encoding='utf-8') as f:
        prisma_content = f.read()
    
    # Domain schema generate करें
    domain_schema = parse_prisma_models(prisma_content, "Purchase Management")
    
    # Save करें
    with open('purchase_management_output.json', 'w', encoding='utf-8') as f:
        import json
        json.dump(domain_schema, f, indent=2)
    
    print(f"✅ Generated {len(domain_schema)} entities")

def example_2_multiple_files():
    """
    Example 2: Multiple Prisma files को batch में convert करना
    """
    print("\n🔄 Example 2: Multiple Files Conversion")
    
    # सभी .prisma files की list
    prisma_files = [
        'Purchase Management.prisma',
        'Inventory.prisma',
        'Asset_Core_Management.prisma'
        # Add more files as needed
    ]
    
    # Batch conversion
    results = convert_multiple_prisma_files(prisma_files)
    
    # Results summary
    print("\n📊 Conversion Summary:")
    for file, result in results.items():
        if 'error' in result:
            print(f"❌ {file}: {result['error']}")
        else:
            print(f"✅ {file}: {result['entities_count']} entities → {result['output_file']}")

def example_3_custom_validation():
    """
    Example 3: Custom validations के साथ
    """
    print("\n🔄 Example 3: Custom Validation Example")
    
    # यहां आप custom validation logic add कर सकते हैं
    # जैसे कि specific field types के लिए special handling
    
    print("Custom validation logic can be added here...")

if __name__ == "__main__":
    print("🚀 Prisma to Domain Converter - Examples")
    print("=" * 50)
    
    # Run examples
    example_1_single_file()
    example_2_multiple_files()
    example_3_custom_validation()
    
    print("\n✅ All examples completed!")
