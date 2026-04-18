"""
Slider 组件增强测试脚本

这个脚本验证 Slider 组件的新功能：
1. 双滑块范围选择 (range=True)
2. 范围值的数据处理
3. 向后兼容性
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from gradio.components.slider import Slider


def test_basic_slider():
    """测试传统单滑块 - 向后兼容性"""
    print("测试 1: 传统单滑块 (向后兼容性)")
    
    slider = Slider(minimum=0, maximum=100, value=50, step=1)
    
    assert slider.minimum == 0
    assert slider.maximum == 100
    assert slider.step == 1
    assert slider.range == False
    
    # 测试预处理
    processed = slider.preprocess(75)
    assert processed == 75
    
    # 测试后处理
    postprocessed = slider.postprocess(80)
    assert postprocessed == 80
    
    print(f"  ✓ 最小值: {slider.minimum}")
    print(f"  ✓ 最大值: {slider.maximum}")
    print(f"  ✓ 步长: {slider.step}")
    print(f"  ✓ 范围模式: {slider.range}")
    print(f"  ✓ 预处理 75: {processed}")
    print(f"  ✓ 后处理 80: {postprocessed}")
    print("  ✓ 通过!\n")


def test_range_slider():
    """测试双滑块范围选择"""
    print("测试 2: 双滑块范围选择 (range=True)")
    
    slider = Slider(minimum=0, maximum=100, value=(25, 75), step=1, range=True)
    
    assert slider.minimum == 0
    assert slider.maximum == 100
    assert slider.step == 1
    assert slider.range == True
    
    # 测试预处理
    processed = slider.preprocess((30, 70))
    assert processed == (30, 70)
    
    # 测试后处理
    postprocessed = slider.postprocess((40, 60))
    assert postprocessed == (40, 60)
    
    print(f"  ✓ 最小值: {slider.minimum}")
    print(f"  ✓ 最大值: {slider.maximum}")
    print(f"  ✓ 步长: {slider.step}")
    print(f"  ✓ 范围模式: {slider.range}")
    print(f"  ✓ 初始值: {slider.initial_value}")
    print(f"  ✓ 预处理 (30, 70): {processed}")
    print(f"  ✓ 后处理 (40, 60): {postprocessed}")
    print("  ✓ 通过!\n")


def test_range_slider_default_value():
    """测试双滑块默认值"""
    print("测试 3: 双滑块默认值 (不提供 value)")
    
    slider = Slider(minimum=10, maximum=50, range=True)
    
    # 不提供 value 时应该使用 (minimum, maximum)
    print(f"  ✓ 最小值: {slider.minimum}")
    print(f"  ✓ 最大值: {slider.maximum}")
    print(f"  ✓ 范围模式: {slider.range}")
    print(f"  ✓ 初始值: {slider.initial_value}")
    assert slider.initial_value == (10, 50)
    print("  ✓ 通过!\n")


def test_api_info():
    """测试 API 信息"""
    print("测试 4: API 信息")
    
    # 单滑块
    single_slider = Slider(minimum=0, maximum=100, value=50)
    single_api = single_slider.api_info()
    print(f"  单滑块 API 类型: {single_api['type']}")
    assert single_api['type'] in ['integer', 'number']
    
    # 双滑块
    range_slider = Slider(minimum=0, maximum=100, value=(25, 75), range=True)
    range_api = range_slider.api_info()
    print(f"  双滑块 API 类型: {range_api['type']}")
    assert range_api['type'] == 'array'
    
    print("  ✓ 通过!\n")


def test_example_payload():
    """测试示例值"""
    print("测试 5: 示例值/负载")
    
    # 单滑块
    single_slider = Slider(minimum=0, maximum=100, value=50)
    single_payload = single_slider.example_payload()
    single_value = single_slider.example_value()
    print(f"  单滑块示例值: {single_value}")
    assert single_value == 0
    
    # 双滑块
    range_slider = Slider(minimum=0, maximum=100, value=(25, 75), range=True)
    range_payload = range_slider.example_payload()
    range_value = range_slider.example_value()
    print(f"  双滑块示例值: {range_value}")
    assert range_value == (0, 100)
    
    print("  ✓ 通过!\n")


def test_preprocess_edge_cases():
    """测试预处理边缘情况"""
    print("测试 6: 预处理边缘情况")
    
    # 双滑块：值顺序错误
    slider = Slider(minimum=0, maximum=100, range=True)
    processed = slider.preprocess((70, 30))
    print(f"  预处理 (70, 30) - 顺序错误: {processed}")
    assert processed == (30, 70)
    
    # 双滑块：边界值
    processed = slider.preprocess((0, 100))
    print(f"  预处理 (0, 100) - 边界值: {processed}")
    assert processed == (0, 100)
    
    print("  ✓ 通过!\n")


def test_postprocess_edge_cases():
    """测试后处理边缘情况"""
    print("测试 7: 后处理边缘情况")
    
    # 单滑块：None 值
    single_slider = Slider(minimum=0, maximum=100)
    processed = single_slider.postprocess(None)
    print(f"  单滑块后处理 None: {processed}")
    assert processed == 0
    
    # 双滑块：None 值
    range_slider = Slider(minimum=10, maximum=90, range=True)
    processed = range_slider.postprocess(None)
    print(f"  双滑块后处理 None: {processed}")
    assert processed == (10, 90)
    
    # 双滑块：使用 list 而非 tuple
    processed = range_slider.postprocess([20, 80])
    print(f"  双滑块后处理 [20, 80]: {processed}")
    assert processed == (20, 80)
    
    print("  ✓ 通过!\n")


def main():
    print("=" * 60)
    print("Slider 组件增强测试")
    print("=" * 60)
    print()
    
    test_basic_slider()
    test_range_slider()
    test_range_slider_default_value()
    test_api_info()
    test_example_payload()
    test_preprocess_edge_cases()
    test_postprocess_edge_cases()
    
    print("=" * 60)
    print("所有测试通过! ✅")
    print("=" * 60)
    print()
    print("使用方法示例:")
    print("-" * 60)
    print("""
import gradio as gr

# 传统单滑块（向后兼容）
gr.Slider(minimum=0, maximum=100, value=50)

# 新增：双滑块范围选择
gr.Slider(minimum=0, maximum=100, value=(25, 75), range=True)

# 双滑块不带初始值（默认使用整个范围）
gr.Slider(minimum=0, maximum=100, range=True)

# 事件处理
slider = gr.Slider(minimum=0, maximum=100, range=True, label="价格范围")
slider.change(lambda x: f"选择的范围: {x}", inputs=[slider], outputs=[gr.Textbox()])
""")
    print()


if __name__ == "__main__":
    main()
