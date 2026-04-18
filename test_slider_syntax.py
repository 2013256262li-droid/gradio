"""
Slider 组件增强语法验证
"""

import ast
import sys

def check_python_syntax(filepath):
    """检查 Python 文件语法"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        ast.parse(content)
        return True, None
    except SyntaxError as e:
        return False, f"语法错误: {e} 行 {e.lineno}"
    except Exception as e:
        return False, f"错误: {e}"

def main():
    print("=" * 60)
    print("Slider 组件增强 - 语法验证")
    print("=" * 60)
    print()
    
    files_to_check = [
        "gradio/components/slider.py",
        "demo/slider_enhanced/run.py"
    ]
    
    all_passed = True
    
    for filepath in files_to_check:
        print(f"检查: {filepath}")
        valid, error = check_python_syntax(filepath)
        if valid:
            print(f"  ✓ 语法正确")
        else:
            print(f"  ✗ {error}")
            all_passed = False
        print()
    
    print("=" * 60)
    if all_passed:
        print("所有 Python 文件语法验证通过! ✅")
    else:
        print("发现语法错误! ❌")
    print("=" * 60)
    
    return all_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
