import type { LoadingStatus } from "@gradio/statustracker";

export type SliderValue = number | [number, number];

export interface SliderEvents {
	change: never;
	input: never;
	release: SliderValue;
	clear_status: LoadingStatus;
}

export interface SliderProps {
	value: SliderValue;
	minimum: number;
	maximum: number;
	step: number;
	buttons: string[] | null;
	info: string | undefined;
	range: boolean;
}
