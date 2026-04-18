<script context="module">
	let _id = 0;
</script>

<script lang="ts">
	import { Gradio } from "@gradio/utils";
	import { Block, BlockTitle } from "@gradio/atoms";
	import { StatusTracker } from "@gradio/statustracker";
	import type { SliderEvents, SliderProps, SliderValue } from "./types";
	import { tick } from "svelte";

	let props = $props();
	let gradio = new Gradio<SliderEvents, SliderProps>(props);
	const INITIAL_VALUE = gradio.props.value;
	let old_value = $state(gradio.props.value);

	let slider_track: HTMLDivElement;
	let thumb_min: HTMLDivElement;
	let thumb_max: HTMLDivElement;
	let number_input_min: HTMLInputElement;
	let number_input_max: HTMLInputElement;

	const id = `range_id_${_id++}`;

	let window_width: number;
	let active_thumb: "min" | "max" | null = null;
	let show_tooltip_min = $state(false);
	let show_tooltip_max = $state(false);
	let hidden_range_input: HTMLInputElement;
	let hidden_range_input_min: HTMLInputElement;
	let hidden_range_input_max: HTMLInputElement;

	let minimum_value = $derived(gradio.props.minimum ?? 0);
	let is_range = $derived(gradio.props.range);

	let current_min = $derived.by(() => {
		if (is_range && Array.isArray(gradio.props.value)) {
			return gradio.props.value[0];
		}
		return gradio.props.minimum;
	});

	let current_max = $derived.by(() => {
		if (is_range && Array.isArray(gradio.props.value)) {
			return gradio.props.value[1];
		}
		if (Array.isArray(gradio.props.value)) {
			return gradio.props.value[0];
		}
		return gradio.props.value as number;
	});

	let single_value = $derived.by(() => {
		if (is_range) return null;
		if (Array.isArray(gradio.props.value)) {
			return gradio.props.value[0];
		}
		return gradio.props.value as number;
	});

	let percentage_min = $derived.by(() => {
		const min = gradio.props.minimum;
		const max = gradio.props.maximum;
		return ((current_min - min) / (max - min)) * 100;
	});

	let percentage_max = $derived.by(() => {
		const min = gradio.props.minimum;
		const max = gradio.props.maximum;
		return ((current_max - min) / (max - min)) * 100;
	});

	let single_percentage = $derived.by(() => {
		if (single_value === null) return 0;
		const min = gradio.props.minimum;
		const max = gradio.props.maximum;
		return ((single_value - min) / (max - min)) * 100;
	});

	function snap_to_step(value: number): number {
		const step = gradio.props.step;
		const min = gradio.props.minimum;
		const stepped = Math.round((value - min) / step) * step + min;
		return Math.max(min, Math.min(gradio.props.maximum, stepped));
	}

	function value_from_percentage(percentage: number): number {
		const min = gradio.props.minimum;
		const max = gradio.props.maximum;
		return min + (percentage / 100) * (max - min);
	}

	async function handle_change() {
		await tick();
		gradio.dispatch("change");
	}

	async function handle_release(): Promise<void> {
		await tick();
		gradio.dispatch("release", gradio.props.value);
		active_thumb = null;
	}

	function clamp_single(): void {
		if (single_value === null) return;
		gradio.dispatch("release", gradio.props.value);
		gradio.props.value = Math.min(
			Math.max(gradio.props.value as number, gradio.props.minimum),
			gradio.props.maximum
		);
	}

	function clamp_range(): void {
		if (!is_range) return;
		gradio.dispatch("release", gradio.props.value);
		let [min_val, max_val] = gradio.props.value as [number, number];
		min_val = Math.max(gradio.props.minimum, min_val);
		max_val = Math.min(gradio.props.maximum, max_val);
		if (min_val > max_val) {
			[min_val, max_val] = [max_val, min_val];
		}
		gradio.props.value = [min_val, max_val];
	}

	let disabled = $derived(!gradio.shared.interactive);

	$effect(() => {
		if (gradio.props.value != old_value) {
			old_value = gradio.props.value;
			handle_change();
		}
	});

	function handle_resize(): void {
		window_width = window.innerWidth;
	}

	function reset_value(): void {
		gradio.props.value = INITIAL_VALUE;
		gradio.dispatch("change");
		gradio.dispatch("release", gradio.props.value);
	}

	async function handle_input(): Promise<void> {
		await tick();
		gradio.dispatch("input");
	}

	function get_track_client_rect(): DOMRect {
		return slider_track.getBoundingClientRect();
	}

	function update_from_pointer(e: MouseEvent | TouchEvent): void {
		if (disabled) return;
		const rect = get_track_client_rect();
		let clientX: number;
		if ("touches" in e) {
			clientX = e.touches[0].clientX;
		} else {
			clientX = e.clientX;
		}
		const percentage = ((clientX - rect.left) / rect.width) * 100;
		let value = snap_to_step(value_from_percentage(percentage));

		if (is_range && active_thumb) {
			const [current_min_val, current_max_val] = gradio.props.value as [number, number];
			if (active_thumb === "min") {
				value = Math.min(value, current_max_val - gradio.props.step);
				gradio.props.value = [value, current_max_val];
			} else {
				value = Math.max(value, current_min_val + gradio.props.step);
				gradio.props.value = [current_min_val, value];
			}
		} else if (!is_range) {
			gradio.props.value = value;
		}
		handle_input();
	}

	function handle_track_click(e: MouseEvent): void {
		if (disabled) return;
		const rect = get_track_client_rect();
		const percentage = ((e.clientX - rect.left) / rect.width) * 100;
		const value = snap_to_step(value_from_percentage(percentage));

		if (is_range) {
			const [current_min_val, current_max_val] = gradio.props.value as [number, number];
			const dist_to_min = Math.abs(value - current_min_val);
			const dist_to_max = Math.abs(value - current_max_val);
			
			if (dist_to_min <= dist_to_max) {
				active_thumb = "min";
				const new_min = Math.min(value, current_max_val - gradio.props.step);
				gradio.props.value = [new_min, current_max_val];
			} else {
				active_thumb = "max";
				const new_max = Math.max(value, current_min_val + gradio.props.step);
				gradio.props.value = [current_min_val, new_max];
			}
		} else {
			gradio.props.value = value;
		}
		handle_input();
		handle_release();
	}

	function handle_pointer_down_min(e: PointerEvent): void {
		if (disabled) return;
		(e.target as HTMLElement).setPointerCapture(e.pointerId);
		active_thumb = "min";
		show_tooltip_min = true;
	}

	function handle_pointer_down_max(e: PointerEvent): void {
		if (disabled) return;
		(e.target as HTMLElement).setPointerCapture(e.pointerId);
		active_thumb = "max";
		show_tooltip_max = true;
	}

	function handle_pointer_down_single(e: PointerEvent): void {
		if (disabled) return;
		(e.target as HTMLElement).setPointerCapture(e.pointerId);
		active_thumb = "max";
	}

	function handle_pointer_move(e: PointerEvent): void {
		if (!active_thumb) return;
		update_from_pointer(e);
	}

	function handle_pointer_up(e: PointerEvent): void {
		if (!active_thumb) return;
		(e.target as HTMLElement).releasePointerCapture(e.pointerId);
		show_tooltip_min = false;
		show_tooltip_max = false;
		handle_release();
	}

	function handle_keydown_min(e: KeyboardEvent): void {
		if (disabled) return;
		const step = gradio.props.step;
		let [min_val, max_val] = gradio.props.value as [number, number];
		
		if (e.key === "ArrowLeft" || e.key === "ArrowDown") {
			e.preventDefault();
			min_val = snap_to_step(min_val - step);
			min_val = Math.max(gradio.props.minimum, min_val);
		} else if (e.key === "ArrowRight" || e.key === "ArrowUp") {
			e.preventDefault();
			min_val = snap_to_step(min_val + step);
			min_val = Math.min(max_val - step, min_val);
		} else if (e.key === "Home") {
			e.preventDefault();
			min_val = gradio.props.minimum;
		} else if (e.key === "End") {
			e.preventDefault();
			min_val = max_val - step;
		} else if (e.key === "PageUp") {
			e.preventDefault();
			const large_step = (gradio.props.maximum - gradio.props.minimum) * 0.1;
			min_val = snap_to_step(min_val + large_step);
			min_val = Math.min(max_val - step, min_val);
		} else if (e.key === "PageDown") {
			e.preventDefault();
			const large_step = (gradio.props.maximum - gradio.props.minimum) * 0.1;
			min_val = snap_to_step(min_val - large_step);
			min_val = Math.max(gradio.props.minimum, min_val);
		} else {
			return;
		}
		
		gradio.props.value = [min_val, max_val];
		handle_input();
	}

	function handle_keydown_max(e: KeyboardEvent): void {
		if (disabled) return;
		const step = gradio.props.step;
		
		if (is_range) {
			let [min_val, max_val] = gradio.props.value as [number, number];
			
			if (e.key === "ArrowLeft" || e.key === "ArrowDown") {
				e.preventDefault();
				max_val = snap_to_step(max_val - step);
				max_val = Math.max(min_val + step, max_val);
			} else if (e.key === "ArrowRight" || e.key === "ArrowUp") {
				e.preventDefault();
				max_val = snap_to_step(max_val + step);
				max_val = Math.min(gradio.props.maximum, max_val);
			} else if (e.key === "Home") {
				e.preventDefault();
				max_val = min_val + step;
			} else if (e.key === "End") {
				e.preventDefault();
				max_val = gradio.props.maximum;
			} else if (e.key === "PageUp") {
				e.preventDefault();
				const large_step = (gradio.props.maximum - gradio.props.minimum) * 0.1;
				max_val = snap_to_step(max_val + large_step);
				max_val = Math.min(gradio.props.maximum, max_val);
			} else if (e.key === "PageDown") {
				e.preventDefault();
				const large_step = (gradio.props.maximum - gradio.props.minimum) * 0.1;
				max_val = snap_to_step(max_val - large_step);
				max_val = Math.max(min_val + step, max_val);
			} else {
				return;
			}
			
			gradio.props.value = [min_val, max_val];
		} else {
			let value = gradio.props.value as number;
			
			if (e.key === "ArrowLeft" || e.key === "ArrowDown") {
				e.preventDefault();
				value = snap_to_step(value - step);
				value = Math.max(gradio.props.minimum, value);
			} else if (e.key === "ArrowRight" || e.key === "ArrowUp") {
				e.preventDefault();
				value = snap_to_step(value + step);
				value = Math.min(gradio.props.maximum, value);
			} else if (e.key === "Home") {
				e.preventDefault();
				value = gradio.props.minimum;
			} else if (e.key === "End") {
				e.preventDefault();
				value = gradio.props.maximum;
			} else if (e.key === "PageUp") {
				e.preventDefault();
				const large_step = (gradio.props.maximum - gradio.props.minimum) * 0.1;
				value = snap_to_step(value + large_step);
				value = Math.min(gradio.props.maximum, value);
			} else if (e.key === "PageDown") {
				e.preventDefault();
				const large_step = (gradio.props.maximum - gradio.props.minimum) * 0.1;
				value = snap_to_step(value - large_step);
				value = Math.max(gradio.props.minimum, value);
			} else {
				return;
			}
			
			gradio.props.value = value;
		}
		
		handle_input();
	}

	function handle_keyup(): void {
		handle_release();
	}

	function format_value(val: number): string {
		if (Number.isInteger(val)) {
			return val.toString();
		}
		return val.toString();
	}
</script>

<svelte:window on:resize={handle_resize} />

<Block
	visible={gradio.shared.visible}
	elem_id={gradio.shared.elem_id}
	elem_classes={gradio.shared.elem_classes}
	container={gradio.shared.container}
	scale={gradio.shared.scale}
	min_width={gradio.shared.min_width}
>
	<StatusTracker
		autoscroll={gradio.shared.autoscroll}
		i18n={gradio.i18n}
		{...gradio.shared.loading_status}
		on_clear_status={() =>
			gradio.dispatch("clear_status", gradio.shared.loading_status)}
	/>

	<div class="wrap">
		<div class="head">
			<label for={id}>
				<BlockTitle
					show_label={gradio.shared.show_label}
					info={gradio.props.info}>{gradio.shared.label || "Slider"}</BlockTitle
				>
			</label>
			<div class="tab-like-container">
				{#if is_range}
					<input
						aria-label={`minimum value input for ${gradio.shared.label}`}
						data-testid="number-input-min"
						type="number"
						value={current_min}
						bind:this={number_input_min}
						min={gradio.props.minimum}
						max={current_max - gradio.props.step}
						on:input={(e) => {
							const val = parseFloat((e.target as HTMLInputElement).value);
							if (!isNaN(val)) {
								gradio.props.value = [val, current_max];
								handle_input();
							}
						}}
						on:blur={clamp_range}
						step={gradio.props.step}
						{disabled}
					/>
					<span class="range-separator">–</span>
					<input
						aria-label={`maximum value input for ${gradio.shared.label}`}
						data-testid="number-input-max"
						type="number"
						value={current_max}
						bind:this={number_input_max}
						min={current_min + gradio.props.step}
						max={gradio.props.maximum}
						on:input={(e) => {
							const val = parseFloat((e.target as HTMLInputElement).value);
							if (!isNaN(val)) {
								gradio.props.value = [current_min, val];
								handle_input();
							}
						}}
						on:blur={clamp_range}
						step={gradio.props.step}
						{disabled}
					/>
				{:else}
					<input
						aria-label={`number input for ${gradio.shared.label}`}
						data-testid="number-input"
						type="number"
						bind:value={gradio.props.value}
						min={gradio.props.minimum}
						max={gradio.props.maximum}
						on:input={handle_input}
						on:blur={clamp_single}
						step={gradio.props.step}
						{disabled}
					/>
				{/if}
				{#if gradio.props.buttons?.includes("reset") ?? true}
					<button
						class="reset-button"
						on:click={reset_value}
						{disabled}
						aria-label="Reset to default value"
						data-testid="reset-button"
					>
						↺
					</button>
				{/if}
			</div>
		</div>

		<div class="slider_input_container">
			<span class="min_value" data-testid="min-value">{minimum_value}</span>
			
			<div 
				class="slider-track"
				bind:this={slider_track}
				on:pointerdown={handle_track_click}
				{disabled}
			>
				{#if is_range}
					<input
						type="range"
						bind:this={hidden_range_input_min}
						data-testid="range-input-min-hidden"
						disabled
						aria-hidden="true"
						style="position: absolute; opacity: 0; pointer-events: none; width: 0; height: 0;"
					/>
					<input
						type="range"
						bind:this={hidden_range_input_max}
						data-testid="range-input-max-hidden"
						disabled
						aria-hidden="true"
						style="position: absolute; opacity: 0; pointer-events: none; width: 0; height: 0;"
					/>
					<div 
						class="slider-range"
						style="left: {percentage_min}%; right: {100 - percentage_max}%;"
					/>
					
					<div 
						class="thumb thumb-min"
						data-testid="range-input-min"
						bind:this={thumb_min}
						style="left: {percentage_min}%;"
						role="slider"
						aria-valuemin={gradio.props.minimum}
						aria-valuemax={current_max - gradio.props.step}
						aria-valuenow={current_min}
						aria-label={`Minimum value for ${gradio.shared.label}`}
						tabindex={disabled ? -1 : 0}
						on:pointerdown={handle_pointer_down_min}
						on:pointermove={handle_pointer_move}
						on:pointerup={handle_pointer_up}
						on:keydown={handle_keydown_min}
						on:keyup={handle_keyup}
						on:focus={() => show_tooltip_min = true}
						on:blur={() => show_tooltip_min = false}
					>
						{#if show_tooltip_min}
							<div class="tooltip">{format_value(current_min)}</div>
						{/if}
					</div>
					
					<div 
						class="thumb thumb-max"
						data-testid="range-input-max"
						bind:this={thumb_max}
						style="left: {percentage_max}%;"
						role="slider"
						aria-valuemin={current_min + gradio.props.step}
						aria-valuemax={gradio.props.maximum}
						aria-valuenow={current_max}
						aria-label={`Maximum value for ${gradio.shared.label}`}
						tabindex={disabled ? -1 : 0}
						on:pointerdown={handle_pointer_down_max}
						on:pointermove={handle_pointer_move}
						on:pointerup={handle_pointer_up}
						on:keydown={handle_keydown_max}
						on:keyup={handle_keyup}
						on:focus={() => show_tooltip_max = true}
						on:blur={() => show_tooltip_max = false}
					>
						{#if show_tooltip_max}
							<div class="tooltip">{format_value(current_max)}</div>
						{/if}
					</div>
				{:else}
					<input
						type="range"
						bind:this={hidden_range_input}
						data-testid="range-input"
						min={gradio.props.minimum}
						max={gradio.props.maximum}
						step={gradio.props.step}
						value={single_value ?? 0}
						disabled
						aria-hidden="true"
						style="position: absolute; opacity: 0; pointer-events: none; width: 0; height: 0;"
					/>
					<div 
						class="slider-range single-range"
						style="width: {single_percentage}%;"
					/>
					
					<div 
						class="thumb thumb-single"
						style="left: {single_percentage}%;"
						role="slider"
						aria-valuemin={gradio.props.minimum}
						aria-valuemax={gradio.props.maximum}
						aria-valuenow={single_value ?? 0}
						aria-label={`range slider for ${gradio.shared.label}`}
						tabindex={disabled ? -1 : 0}
						on:pointerdown={handle_pointer_down_single}
						on:pointermove={handle_pointer_move}
						on:pointerup={handle_pointer_up}
						on:keydown={handle_keydown_max}
						on:keyup={handle_keyup}
					/>
				{/if}
			</div>
			
			<span class="max_value" data-testid="max-value"
				>{gradio.props.maximum}</span
			>
		</div>
	</div>
</Block>

<style>
	.wrap {
		display: flex;
		flex-direction: column;
		width: 100%;
	}

	.head {
		margin-bottom: var(--size-2);
		display: flex;
		justify-content: space-between;
		align-items: flex-start;
		flex-wrap: wrap;
		width: 100%;
	}

	.head > label {
		flex: 1;
	}

	.head > .tab-like-container {
		margin-left: auto;
		order: 1;
	}

	.slider_input_container {
		display: flex;
		align-items: center;
		gap: var(--size-2);
	}

	.slider-track {
		position: relative;
		width: 100%;
		height: var(--size-2);
		background: var(--neutral-200);
		border-radius: var(--radius-xl);
		min-width: var(--size-28);
		cursor: pointer;
	}

	.slider-track[disabled] {
		cursor: not-allowed;
		opacity: 0.6;
	}

	.slider-range {
		position: absolute;
		top: 0;
		height: 100%;
		background-color: var(--slider-color);
		border-radius: var(--radius-xl);
	}

	.single-range {
		left: 0;
	}

	.thumb {
		position: absolute;
		top: 50%;
		transform: translate(-50%, -50%);
		width: var(--size-4);
		height: var(--size-4);
		background-color: white;
		border-radius: 50%;
		box-shadow:
			0 0 0 1px rgba(247, 246, 246, 0.739),
			1px 1px 4px rgba(0, 0, 0, 0.1);
		cursor: pointer;
		transition: box-shadow 0.15s ease, transform 0.15s ease;
		z-index: 2;
	}

	.thumb:hover:not(:focus-visible) {
		transform: translate(-50%, -50%) scale(1.1);
		box-shadow:
			0 0 0 1px rgba(247, 246, 246, 0.739),
			0 0 0 2px var(--slider-color),
			2px 2px 6px rgba(0, 0, 0, 0.15);
	}

	.thumb:focus-visible {
		outline: none;
		box-shadow:
			0 0 0 1px rgba(247, 246, 246, 0.739),
			0 0 0 3px var(--color-accent);
	}

	.slider-track[disabled] .thumb {
		background-color: var(--body-text-color-subdued);
		cursor: not-allowed;
	}

	.tooltip {
		position: absolute;
		bottom: 120%;
		left: 50%;
		transform: translateX(-50%);
		background: var(--body-background-fill);
		color: var(--body-text-color);
		padding: var(--size-1) var(--size-2);
		border-radius: var(--radius-sm);
		font-size: var(--text-sm);
		white-space: nowrap;
		box-shadow: var(--shadow-drop);
		border: 1px solid var(--border-color);
		animation: tooltip-fade 0.15s ease;
	}

	.tooltip::after {
		content: '';
		position: absolute;
		top: 100%;
		left: 50%;
		transform: translateX(-50%);
		border: 4px solid transparent;
		border-top-color: var(--border-color);
	}

	@keyframes tooltip-fade {
		from {
			opacity: 0;
			transform: translateX(-50%) translateY(2px);
		}
		to {
			opacity: 1;
			transform: translateX(-50%) translateY(0);
		}
	}

	input[type="number"] {
		display: block;
		outline: none;
		border: 1px solid var(--input-border-color);
		border-radius: var(--radius-sm);
		background: var(--input-background-fill);
		padding: var(--size-2) var(--size-3);
		height: var(--size-8);
		color: var(--body-text-color);
		font-size: var(--input-text-size);
		line-height: var(--line-sm);
		text-align: center;
		min-width: var(--size-16);
		transition: border-color 0.15s ease-in-out;
	}

	input[type="number"]:focus {
		box-shadow: none;
		border-width: 2px;
	}

	input:disabled,
	input[disabled] {
		-webkit-text-fill-color: var(--body-text-color);
		opacity: 1;
		cursor: not-allowed;
	}

	input::placeholder {
		color: var(--input-placeholder-color);
	}

	.min_value,
	.max_value {
		font-size: var(--text-sm);
		color: var(--body-text-color-subdued);
	}

	.min_value {
		margin-right: var(--size-0-5);
	}

	.max_value {
		margin-left: var(--size-0-5);
		margin-right: var(--size-0-5);
	}

	.range-separator {
		display: flex;
		align-items: center;
		padding: 0 var(--size-1);
		color: var(--body-text-color-subdued);
		font-size: var(--text-sm);
	}

	@media (max-width: 480px) {
		.min_value,
		.max_value {
			display: none;
		}
	}

	@media (max-width: 520px) {
		.head {
			gap: var(--size-3);
		}
	}

	@media (max-width: 420px) {
		.head .tab-like-container {
			margin-bottom: var(--size-4);
		}
	}

	.tab-like-container {
		display: flex;
		align-items: stretch;
		border: 1px solid var(--input-border-color);
		border-radius: var(--radius-sm);
		overflow: hidden;
		height: var(--size-6);
	}

	.tab-like-container input[type="number"] {
		border: none;
		border-radius: 0;
		padding: var(--size-1) var(--size-2);
		height: 100%;
		min-width: var(--size-12);
		font-size: var(--text-sm);
	}

	.tab-like-container input[type="number"]:first-child {
		border-radius: 3px 0 0px 3px;
	}

	.tab-like-container input[type="number"]:focus {
		box-shadow: inset 0 0 0 1px var(--color-accent);
	}

	.reset-button {
		display: flex;
		align-items: center;
		justify-content: center;
		background: none;
		border: none;
		border-left: 1px solid var(--input-border-color);
		cursor: pointer;
		font-size: var(--text-sm);
		color: var(--body-text-color);
		padding: 0 var(--size-2);
		min-width: var(--size-6);
		transition: background-color 0.15s ease-in-out;
	}

	.reset-button:hover:not(:disabled) {
		background-color: var(--background-fill-secondary);
	}

	.reset-button:disabled {
		opacity: 0.5;
		cursor: not-allowed;
	}
</style>
