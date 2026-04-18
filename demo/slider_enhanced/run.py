import gradio as gr
import numpy as np


def format_range_value(value):
    if isinstance(value, (tuple, list)) and len(value) == 2:
        return f"范围: [{value[0]}, {value[1]}] (差值: {value[1] - value[0]:.2f})"
    return f"值: {value}"


def generate_bell_curve(min_val, max_val, bins=100):
    x = np.linspace(min_val, max_val, bins)
    mean = (min_val + max_val) / 2
    std = (max_val - min_val) / 6
    y = np.exp(-((x - mean) ** 2) / (2 * std ** 2))
    return list(x), list(y)


def update_visualization(range_val):
    min_v, max_v = range_val
    x, y = generate_bell_curve(min_v, max_v)
    return {
        "type": "line",
        "data": [{"x": x, "y": y}],
        "layout": {
            "title": f"范围可视化: [{min_v}, {max_v}]",
            "xaxis": {"title": "值"},
            "yaxis": {"title": "密度"},
            "margin": {"t": 40, "b": 40, "l": 40, "r": 40}
        }
    }


def compare_single_vs_range(single_val, range_val):
    single_info = f"单滑块值: {single_val}"
    range_info = f"双滑块范围: [{range_val[0]}, {range_val[1]}]"
    return f"{single_info}\n{range_info}"


with gr.Blocks(title="Slider 组件增强演示") as demo:
    gr.Markdown("""
    # 🎚️ Slider 组件增强演示
    
    本演示展示了增强后的 Slider 组件的所有新功能：
    
    1. **双滑块范围选择** (`range=True`) - 支持选择一个值范围
    2. **实时值提示 (Tooltip)** - 拖动时显示当前值
    3. **增强的键盘导航** - 支持 PageUp/PageDown 大步调整
    4. **完全向后兼容** - 传统单滑块模式仍然可用
    """)
    
    with gr.Tab("1. 基础演示"):
        gr.Markdown("""
        ## 基础功能对比
        
        左边是**传统单滑块**，右边是**新增的双滑块范围选择**。
        试着拖动滑块，观察 tooltip 和高亮区域的变化！
        """)
        
        with gr.Row():
            with gr.Column():
                gr.Markdown("### 传统单滑块")
                single_slider = gr.Slider(
                    minimum=0,
                    maximum=100,
                    value=50,
                    label="单值选择",
                    info="选择一个单一的值",
                    step=1
                )
                single_output = gr.Textbox(label="当前值")
                single_slider.change(lambda x: f"值: {x}", single_slider, single_output)
            
            with gr.Column():
                gr.Markdown("### 双滑块范围选择 (新增)")
                range_slider = gr.Slider(
                    minimum=0,
                    maximum=100,
                    value=(25, 75),
                    label="范围选择",
                    info="选择一个值范围 (range=True)",
                    step=1,
                    range=True
                )
                range_output = gr.Textbox(label="当前范围")
                range_slider.change(format_range_value, range_slider, range_output)
    
    with gr.Tab("2. 键盘导航演示"):
        gr.Markdown("""
        ## ⌨️ 增强的键盘导航
        
        点击滑块手柄后，使用以下键盘快捷键：
        
        | 按键 | 功能 |
        |------|------|
        | ← / ↓ | 减小一个步长 |
        | → / ↑ | 增加一个步长 |
        | PageUp | 大步增加 (范围的 10%) |
        | PageDown | 大步减小 (范围的 10%) |
        | Home | 跳到最小值 |
        | End | 跳到最大值 |
        
        对于**双滑块**，每个手柄都可以独立使用键盘操作！
        """)
        
        keyboard_slider = gr.Slider(
            minimum=-100,
            maximum=100,
            value=(0, 50),
            label="使用键盘操作这个双滑块",
            info="点击左/右滑块手柄，然后用键盘操作",
            step=5,
            range=True
        )
        keyboard_output = gr.Textbox(label="当前范围")
        keyboard_slider.change(format_range_value, keyboard_slider, keyboard_output)
    
    with gr.Tab("3. 实际应用示例"):
        gr.Markdown("""
        ## 📊 实际应用：价格范围筛选器
        
        双滑块在实际应用中非常有用，例如：
        - 价格范围筛选
        - 日期范围选择
        - 数值范围过滤
        """)
        
        with gr.Row():
            with gr.Column(scale=2):
                price_range = gr.Slider(
                    minimum=0,
                    maximum=10000,
                    value=(1000, 5000),
                    label="价格范围 (元)",
                    info="拖动来筛选价格范围",
                    step=100,
                    range=True
                )
                
                with gr.Row():
                    gr.Textbox(label="最低价格", interactive=False, value=1000)
                    gr.Textbox(label="最高价格", interactive=False, value=5000)
                
                gr.Markdown("""
                ### 事件说明
                
                - **change**: 值变化时触发（实时）
                - **release**: 松开鼠标时触发（用于性能敏感操作）
                - **input**: 拖动过程中触发（用于实时预览）
                """)
            
            with gr.Column(scale=1):
                gr.Markdown("### 筛选结果")
                filter_output = gr.Textbox(label="筛选条件", lines=5)
                min_price = gr.Textbox(label="筛选最低价", visible=False)
                max_price = gr.Textbox(label="筛选最高价", visible=False)
                
                def update_filter(price_range):
                    min_p, max_p = price_range
                    return (
                        f"筛选价格在 {min_p} 到 {max_p} 元之间的商品\n\n"
                        f"预计匹配数量: {int((max_p - min_p) / 100)} 件",
                        f"{min_p}",
                        f"{max_p}"
                    )
                
                price_range.change(
                    update_filter,
                    inputs=[price_range],
                    outputs=[filter_output, min_price, max_price]
                )
    
    with gr.Tab("4. 随机化演示"):
        gr.Markdown("""
        ## 🎲 随机化功能
        
        双滑块也支持 `randomize=True` 参数，会在页面加载时随机生成一个有效的范围值。
        """)
        
        with gr.Row():
            gr.Slider(
                minimum=0,
                maximum=100,
                label="随机范围值",
                info="刷新页面查看随机值",
                randomize=True,
                range=True
            )
            gr.Slider(
                minimum=0,
                maximum=100,
                label="传统随机值",
                info="刷新页面查看随机值",
                randomize=True
            )
    
    with gr.Tab("5. 输入输出模式"):
        gr.Markdown("""
        ## 🔄 作为输入和输出组件
        
        双滑块可以像其他组件一样，作为函数的输入和输出。
        """)
        
        with gr.Row():
            with gr.Column():
                input_range = gr.Slider(
                    minimum=0,
                    maximum=100,
                    value=(20, 80),
                    label="输入范围",
                    range=True
                )
                btn_process = gr.Button("处理范围")
            
            with gr.Column():
                output_range = gr.Slider(
                    minimum=0,
                    maximum=200,
                    value=(0, 100),
                    label="输出范围 (扩大一倍)",
                    range=True
                )
                output_info = gr.Textbox(label="处理信息")
        
        def process_range(input_vals):
            min_v, max_v = input_vals
            new_min = min_v * 2
            new_max = max_v * 2
            info = f"原始范围: [{min_v}, {max_v}]\n处理后范围: [{new_min}, {new_max}]\n范围宽度: {max_v - min_v} → {new_max - new_min}"
            return (new_min, new_max), info
        
        btn_process.click(
            process_range,
            inputs=[input_range],
            outputs=[output_range, output_info]
        )
        
        input_range.release(
            process_range,
            inputs=[input_range],
            outputs=[output_range, output_info]
        )
    
    gr.Markdown("""
    ---
    
    ## 📝 总结
    
    增强后的 Slider 组件提供了以下新功能：
    
    1. **`range=True`** - 启用双滑块范围选择模式
    2. **Tooltip 显示** - 拖动时显示当前值（聚焦时也显示）
    3. **增强的键盘导航** - 支持 PageUp/PageDown 大步调整
    4. **完全向后兼容** - 不设置 `range` 时保持原有行为
    
    所有现有的 Slider 用法都可以继续使用，新功能是完全可选的！
    """)


if __name__ == "__main__":
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False
    )
