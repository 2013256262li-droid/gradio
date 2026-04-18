<script lang="ts">
	export let value: string | number | [number, number];
	export let type: "gallery" | "table";
	export let selected = false;
	export let range = false;

	function formatValue(): string {
		if (Array.isArray(value)) {
			return `${value[0]} – ${value[1]}`;
		}
		if (typeof value === "number") {
			if (Number.isInteger(value)) {
				return value.toString();
			}
			return value.toString();
		}
		return value;
	}
</script>

<div
	class:table={type === "table"}
	class:gallery={type === "gallery"}
	class:selected
	class:range-display={range}
>
	{formatValue()}
</div>

<style>
	.gallery {
		padding: var(--size-1) var(--size-2);
	}
	
	.range-display {
		font-variant-numeric: tabular-nums;
	}
</style>
