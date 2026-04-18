"""gr.Slider() component."""

from __future__ import annotations

import json
import math
import random
from collections.abc import Callable, Sequence
from typing import TYPE_CHECKING, Any, Literal, Tuple, Union

from gradio_client.documentation import document

from gradio.components.base import Component, FormComponent
from gradio.components.number import Number
from gradio.events import Events
from gradio.exceptions import Error
from gradio.i18n import I18nData

if TYPE_CHECKING:
    from gradio.components import Timer

SliderValue = Union[float, Tuple[float, float]]


@document()
class Slider(FormComponent):
    """
    Creates a slider that ranges from {minimum} to {maximum} with a step size of {step}.
    If `range=True`, creates a dual-range slider for selecting a value range.

    Demos: sentence_builder, slider_release, interface_random_slider, blocks_random_slider
    """

    EVENTS = [Events.change, Events.input, Events.release]

    def __init__(
        self,
        minimum: float = 0,
        maximum: float = 100,
        value: SliderValue | Callable | None = None,
        *,
        step: float | None = None,
        precision: int | None = None,
        label: str | I18nData | None = None,
        info: str | I18nData | None = None,
        every: Timer | float | None = None,
        inputs: Component | Sequence[Component] | set[Component] | None = None,
        show_label: bool | None = None,
        container: bool = True,
        scale: int | None = None,
        min_width: int = 160,
        interactive: bool | None = None,
        visible: bool | Literal["hidden"] = True,
        elem_id: str | None = None,
        elem_classes: list[str] | str | None = None,
        render: bool = True,
        key: int | str | tuple[int | str, ...] | None = None,
        preserved_by_key: list[str] | str | None = "value",
        randomize: bool = False,
        buttons: list[Literal["reset"]] | None = None,
        range: bool = False,
    ):
        """
        Parameters:
            minimum: minimum value for slider. When used as an input, if a user provides a smaller value, a gr.Error exception is raised by the backend.
            maximum: maximum value for slider. When used as an input, if a user provides a larger value, a gr.Error exception is raised by the backend.
            value: default value for slider. If `range=True`, this should be a tuple of (min_value, max_value). If a function is provided, the function will be called each time the app loads to set the initial value of this component. Ignored if randomized=True.
            step: increment between slider values.
            precision: Precision to round input/output to. If set to 0, will round to nearest integer and convert type to int. If None, no rounding happens.
            label: the label for this component, displayed above the component if `show_label` is `True` and is also used as the header if there are a table of examples for this component. If None and used in a `gr.Interface`, the label will be the name of the parameter this component corresponds to.
            info: additional component description, appears below the label in smaller font. Supports markdown / HTML syntax.
            every: Continously calls `value` to recalculate it if `value` is a function (has no effect otherwise). Can provide a Timer whose tick resets `value`, or a float that provides the regular interval for the reset Timer.
            inputs: Components that are used as inputs to calculate `value` if `value` is a function (has no effect otherwise). `value` is recalculated any time the inputs change.
            show_label: if True, will display label.
            container: If True, will place the component in a container - providing some extra padding around the border.
            scale: relative size compared to adjacent Components. For example if Components A and B are in a Row, and A has scale=2, and B has scale=1, A will be twice as wide as B. Should be an integer. scale applies in Rows, and to top-level Components in Blocks where fill_height=True.
            min_width: minimum pixel width, will wrap if not sufficient screen space to satisfy this value. If a certain scale value results in this Component being narrower than min_width, the min_width parameter will be respected first.
            interactive: if True, slider will be adjustable; if False, adjusting will be disabled. If not provided, this is inferred based on whether the component is used as an input or output.
            visible: If False, component will be hidden. If "hidden", component will be visually hidden and not take up space in the layout but still exist in the DOM
            elem_id: An optional string that is assigned as the id of this component in the HTML DOM. Can be used for targeting CSS styles.
            elem_classes: An optional list of strings that are assigned as the classes of this component in the HTML DOM. Can be used for targeting CSS styles.
            render: If False, component will not render be rendered in the Blocks context. Should be used if the intention is to assign event listeners now but render the component later.
            key: in a gr.render, Components with the same key across re-renders are treated as the same component, not a new component. Properties set in 'preserved_by_key' are not reset across a re-render.
            preserved_by_key: A list of parameters from this component's constructor. Inside a gr.render() function, if a component is re-rendered with the same key, these (and only these) parameters will be preserved in the UI (if they have been changed by the user or an event listener) instead of re-rendered based on the values provided during constructor.
            randomize: If True, the value of the slider when the app loads is taken uniformly at random from the range given by the minimum and maximum.
            buttons: A list of buttons to show for the component. Currently, the only valid option is "reset". The "reset" button allows the user to reset the slider to its default value. By default, no buttons are shown.
            range: If True, the slider will have two handles to select a range of values. The `value` parameter should be a tuple of (min_value, max_value) in this case.
        """
        self.minimum = minimum
        self.maximum = maximum
        self.precision = precision
        self.range = range
        
        if step is None:
            difference = maximum - minimum
            power = math.floor(math.log10(difference) - 2)
            self.step = 10**power
        else:
            self.step = step
        
        self.buttons = buttons
        
        if range:
            if value is None:
                value = (minimum, maximum)
            elif isinstance(value, (tuple, list)) and len(value) == 2:
                value = (
                    max(minimum, min(value[0], value[1])),
                    min(maximum, max(value[0], value[1]))
                )
            else:
                raise Error(
                    f"When `range=True`, the `value` parameter must be a tuple of two numbers, but got: {value}"
                )
        
        if randomize:
            if range:
                value = self._get_random_range_value
            else:
                value = self.get_random_value
        
        super().__init__(
            label=label,
            info=info,
            every=every,
            inputs=inputs,
            show_label=show_label,
            container=container,
            scale=scale,
            min_width=min_width,
            interactive=interactive,
            visible=visible,
            elem_id=elem_id,
            elem_classes=elem_classes,
            render=render,
            key=key,
            preserved_by_key=preserved_by_key,
            value=value,
        )

    def api_info(self) -> dict[str, Any]:
        if self.range:
            return {
                "type": "array",
                "items": {"type": "integer" if self.precision == 0 else "number"},
                "description": f"tuple of two numeric values between {self.minimum} and {self.maximum}",
            }
        return {
            "type": "integer" if self.precision == 0 else "number",
            "description": f"numeric value between {self.minimum} and {self.maximum}",
        }

    def example_payload(self) -> Any:
        if self.range:
            return (self.minimum, self.maximum)
        return self.minimum

    def example_value(self) -> Any:
        if self.range:
            return (self.minimum, self.maximum)
        return self.minimum

    def _round_to_step(self, value: float) -> float:
        n_decimals = max(str(self.step)[::-1].find("."), 0)
        value = round(round(value / self.step) * self.step, n_decimals)
        if n_decimals == 0:
            value = int(value)
        return value

    def get_random_value(self):
        n_steps = int((self.maximum - self.minimum) / self.step)
        step = random.randint(0, n_steps)
        value = self.minimum + step * self.step
        return self._round_to_step(value)

    def _get_random_range_value(self) -> Tuple[float, float]:
        n_steps = int((self.maximum - self.minimum) / self.step)
        step1 = random.randint(0, n_steps - 1)
        step2 = random.randint(step1 + 1, n_steps)
        value1 = self.minimum + step1 * self.step
        value2 = self.minimum + step2 * self.step
        return (self._round_to_step(value1), self._round_to_step(value2))

    def postprocess(
        self, value: SliderValue | None
    ) -> SliderValue:
        """
        Parameters:
            value: Expects an {int}, {float}, or tuple of two numbers returned from function.
        Returns:
            The value of the slider within the range. If `range=True`, returns a tuple.
        """
        if self.range:
            if value is None:
                return (
                    Number.round_to_precision(self.minimum, self.precision),
                    Number.round_to_precision(self.maximum, self.precision)
                )
            if isinstance(value, (tuple, list)) and len(value) == 2:
                min_val = max(self.minimum, min(value[0], value[1]))
                max_val = min(self.maximum, max(value[0], value[1]))
                return (
                    Number.round_to_precision(min_val, self.precision),
                    Number.round_to_precision(max_val, self.precision)
                )
            raise Error(
                f"When `range=True`, the value must be a tuple of two numbers, but got: {value}"
            )
        return Number.round_to_precision(
            self.minimum if value is None else value, self.precision
        )

    def preprocess(
        self, payload: SliderValue
    ) -> SliderValue:
        """
        Parameters:
            payload: slider value (single number or tuple of two numbers if range=True)
        Returns:
            Passes slider value into the function.
        """
        if self.range:
            if isinstance(payload, (tuple, list)) and len(payload) == 2:
                min_val, max_val = payload
                Number.raise_if_out_of_bounds(min_val, self.minimum, self.maximum)
                Number.raise_if_out_of_bounds(max_val, self.minimum, self.maximum)
                if min_val > max_val:
                    min_val, max_val = max_val, min_val
                return (
                    Number.round_to_precision(min_val, self.precision),
                    Number.round_to_precision(max_val, self.precision)
                )
            raise Error(
                f"When `range=True`, the payload must be a tuple of two numbers, but got: {payload}"
            )
        Number.raise_if_out_of_bounds(payload, self.minimum, self.maximum)
        return Number.round_to_precision(payload, self.precision)

    def read_from_flag(self, payload: Any):
        """Sliders are stored as strings in the flagging file, so we need to parse them as json."""
        return json.loads(payload)
