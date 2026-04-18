import gradio as gr

def format_single(value):
    return f"当前值: {value}"

def format_range(value):
    return f"当前范围: {value[0]} - {value[1]}"

def on_release_single(value):
    return f"释放时值: {value}"

def on_release_range(value):
    return f"释放时范围: {value[0]} - {value[1]}"

def price_filter(price_range):
    min_price, max_price = price_range
    return f"筛选价格范围: ¥{min_price} - ¥{max_price}"

with gr.Blocks(title="Slider 滑块组件演示") as demo:
    gr.Markdown("# Slider 滑块组件演示")
    gr.Markdown("## 支持单滑块和双滑块范围选择两种模式")
    
    with gr.Tab("基础对比"):
        gr.Markdown("### 单滑块 vs 双滑块对比")
        
        with gr.Row():
            with gr.Column():
                gr.Markdown("#### 单滑块 (range=False)")
                slider_single = gr.Slider(
                    minimum=0,
                    maximum=100,
                    value=50,
                    step=1,
                    label="单滑块",
                    info="使用原生 input[type='range'] 实现",
                    range=False
                )
                output_single = gr.Textbox(label="实时更新")
                output_single_release = gr.Textbox(label="释放时更新")
                
                slider_single.input(format_single, inputs=slider_single, outputs=output_single)
                slider_single.release(on_release_single, inputs=slider_single, outputs=output_single_release)
            
            with gr.Column():
                gr.Markdown("#### 双滑块范围选择 (range=True)")
                slider_range = gr.Slider(
                    minimum=0,
                    maximum=100,
                    value=(20, 80),
                    step=1,
                    label="双滑块范围",
                    info="使用自定义实现，支持范围选择",
                    range=True
                )
                output_range = gr.Textbox(label="实时更新")
                output_range_release = gr.Textbox(label="释放时更新")
                
                slider_range.input(format_range, inputs=slider_range, outputs=output_range)
                slider_range.release(on_release_range, inputs=slider_range, outputs=output_range_release)
    
    with gr.Tab("键盘导航"):
        gr.Markdown("### 键盘导航支持")
        gr.Markdown("""
        - **Arrow Left/Right** 或 **Arrow Up/Down**: 单步调整
        - **Page Up/Page Down**: 大步调整 (范围的 10%)
        - **Home**: 跳到最小值
        - **End**: 跳到最大值
        """)
        
        with gr.Row():
            slider_keyboard = gr.Slider(
                minimum=0,
                maximum=100,
                value=50,
                step=1,
                label="单滑块键盘测试",
                buttons=["reset"]
            )
            output_keyboard = gr.Textbox(label="值")
            
            slider_range_keyboard = gr.Slider(
                minimum=0,
                maximum=100,
                value=(30, 70),
                step=1,
                label="双滑块键盘测试",
                range=True,
                buttons=["reset"]
            )
            output_range_keyboard = gr.Textbox(label="范围")
        
        slider_keyboard.input(lambda x: f"当前值: {x}", inputs=slider_keyboard, outputs=output_keyboard)
        slider_range_keyboard.input(lambda x: f"当前范围: {x[0]} - {x[1]}", inputs=slider_range_keyboard, outputs=output_range_keyboard)
    
    with gr.Tab("实际应用"):
        gr.Markdown("### 实际应用示例：价格范围筛选器")
        
        with gr.Row():
            price_slider = gr.Slider(
                minimum=0,
                maximum=10000,
                value=(1000, 5000),
                step=100,
                label="价格范围 (¥)",
                range=True,
                buttons=["reset"]
            )
        
        price_result = gr.Textbox(label="筛选结果")
        
        price_slider.change(price_filter, inputs=price_slider, outputs=price_result)
    
    with gr.Tab("更多选项"):
        gr.Markdown("### 测试各种步长和范围")
        
        with gr.Row():
            slider_decimal = gr.Slider(
                minimum=-1,
                maximum=1,
                value=0,
                step=0.01,
                label="小数范围 (步长 0.01)",
                range=False
            )
            output_decimal = gr.Textbox(label="值")
            
            slider_decimal_range = gr.Slider(
                minimum=-1,
                maximum=1,
                value=(-0.5, 0.5),
                step=0.01,
                label="小数范围 (步长 0.01)",
                range=True
            )
            output_decimal_range = gr.Textbox(label="范围")
        
        slider_decimal.input(lambda x: f"值: {x}", inputs=slider_decimal, outputs=output_decimal)
        slider_decimal_range.input(lambda x: f"范围: {x[0]} - {x[1]}", inputs=slider_decimal_range, outputs=output_decimal_range)
        
        with gr.Row():
            slider_negative = gr.Slider(
                minimum=-50,
                maximum=50,
                value=0,
                step=5,
                label="负数范围",
                range=False
            )
            output_negative = gr.Textbox(label="值")
            
            slider_negative_range = gr.Slider(
                minimum=-50,
                maximum=50,
                value=(-20, 20),
                step=5,
                label="负数范围",
                range=True
            )
            output_negative_range = gr.Textbox(label="范围")
        
        slider_negative.input(lambda x: f"值: {x}", inputs=slider_negative, outputs=output_negative)
        slider_negative_range.input(lambda x: f"范围: {x[0]} - {x[1]}", inputs=slider_negative_range, outputs=output_negative_range)

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7860)
