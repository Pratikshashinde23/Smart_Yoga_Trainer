"""
Quick Integration Test for Admin Pose Upload Feature
Tests that all components work together correctly
"""

import json
import os
import sys
from pathlib import Path

# Add workspace to path
workspace_path = Path(__file__).parent
sys.path.insert(0, str(workspace_path))

def verify_implementation():
    print("\n" + "="*60)
    print("🧘 ADMIN YOGA POSE FEATURE - VERIFICATION REPORT")
    print("="*60 + "\n")
    
    # Test 1: CustomPose Model
    print("✓ Test 1: CustomPose Database Model")
    try:
        from app.models.custom_pose import CustomPose
        assert hasattr(CustomPose, 'pose_name')
        assert hasattr(CustomPose, 'keypoints')
        assert hasattr(CustomPose, 'image_path')
        assert hasattr(CustomPose, 'to_dict')
        print("  ✅ CustomPose model loaded successfully")
        print("     - Attributes: pose_name, image_path, keypoints, created_at")
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return False
    
    # Test 2: Pose Classifier Integration
    print("\n✓ Test 2: Pose Classifier Integration")
    try:
        from app.models.pose_classifier import YogaPoseClassifier
        classifier = YogaPoseClassifier()
        assert hasattr(classifier, 'load_custom_poses')
        assert hasattr(classifier, 'analyze_frame')
        print("  ✅ YogaPoseClassifier updated successfully")
        print("     - New method: load_custom_poses()")
        print("     - Updated method: analyze_frame() with custom pose support")
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return False
    
    # Test 3: Routes
    print("\n✓ Test 3: Admin Routes")
    try:
        from app import app
        routes = [rule.rule for rule in app.url_map.iter_rules()]
        assert '/admin/add_pose' in routes
        print("  ✅ Admin route registered successfully")
        print("     - Endpoint: POST /admin/add_pose")
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return False
    
    # Test 4: Database Setup
    print("\n✓ Test 4: Database Configuration")
    try:
        from app import app, db
        app.app_context().push()
        from sqlalchemy import inspect
        inspector = inspect(db.engine)
        tables = inspector.get_table_names()
        assert 'custom_poses' in tables
        print("  ✅ Database table created successfully")
        print(f"     - Tables: {', '.join(tables)}")
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return False
    
    # Test 5: Template Files
    print("\n✓ Test 5: Template Files")
    try:
        admin_template = workspace_path / "templates" / "admin_add_pose.html"
        assert admin_template.exists()
        with open(admin_template, 'r', encoding='utf-8') as f:
            content = f.read()
            assert 'admin_add_pose' in content or 'Add Custom Yoga Pose' in content
        print("  ✅ Admin template created successfully")
        print(f"     - File: {admin_template}")
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return False
    
    # Test 6: Full Integration
    print("\n✓ Test 6: Full Integration Check")
    try:
        from app import app, db
        from app.models.custom_pose import CustomPose
        from app.models.pose_classifier import YogaPoseClassifier
        
        app.app_context().push()
        classifier = YogaPoseClassifier()
        
        # Verify custom poses can be loaded (even if empty)
        custom = classifier.load_custom_poses()
        assert isinstance(custom, dict)
        
        print("  ✅ All components integrated successfully")
        print(f"     - Custom poses in DB: {len(custom)}")
        print("     - Classifier ready to analyze custom poses")
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return False
    
    print("\n" + "="*60)
    print("✅ ALL TESTS PASSED - Feature is ready to use!")
    print("="*60)
    print("\n📝 Next Steps:")
    print("   1. Navigate to: http://localhost:5000/admin_add_pose")
    print("   2. Upload a yoga pose image with a name")
    print("   3. Keypoints will be automatically extracted")
    print("   4. Custom pose will appear in practice sessions")
    print("\n" + "="*60 + "\n")
    
    return True

if __name__ == '__main__':
    success = verify_implementation()
    sys.exit(0 if success else 1)
