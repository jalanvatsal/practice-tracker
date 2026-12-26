/** Return round axis ticks from 0 up to at least `max`. */
export function ticks(max: number, count = 4): number[] {
  const rough = Math.max(max, 1) / count;
  const magnitude = 10 ** Math.floor(Math.log10(rough));
  const step = Math.max(
    1,
    [1, 1.5, 2, 2.5, 5, 10].map((n) => n * magnitude).find((n) => n >= rough)!,
  );
  const steps = Math.ceil(Math.max(max, 1) / step);
  return Array.from({ length: steps + 1 }, (_, i) => i * step);
}
