
import gradio as gr
from gradio_testcc import TestCC


example = TestCC().example_value()

demo = gr.Interface(
    lambda x:x,
    TestCC(),  # interactive version of your component
    TestCC(),  # static version of your component
    # examples=[[example]],  # uncomment this line to view the "example version" of your component
)


if __name__ == "__main__":
    demo.launch()
