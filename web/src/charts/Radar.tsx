import type { StyleTotal } from "../api";
import type { Focus } from "../Review";
import { useTip } from "../ui";
import { ticks } from "./scale";

const RADIUS = 120;

interface Props {
  styles: StyleTotal[];
  focus: Focus;
  onFocus: (focus: Focus) => void;
}

export function Radar({ styles, focus, onFocus }: Props) {
  const tip = useTip();
  const rings = ticks(Math.max(...styles.map((s) => s.minutes)));
  const max = rings.at(-1)!;

  const point = (index: number, radius: number) => {
    const angle = (index / styles.length) * 2 * Math.PI - Math.PI / 2;
    return [Math.cos(angle) * radius, Math.sin(angle) * radius] as const;
  };
  const outline = (radius: (index: number) => number) =>
    styles.map((_, i) => point(i, radius(i)).join(",")).join(" ");

  return (
    <div className="radar">
      <svg viewBox="-200 -160 400 320" role="group" aria-label="Minutes by style">
        {rings.slice(1).map((ring) => (
          <polygon key={ring} className="grid" points={outline(() => (ring / max) * RADIUS)} />
        ))}
        {styles.map(({ style }, i) => {
          const [x, y] = point(i, RADIUS);
          return <line key={style} className="grid" x2={x} y2={y} />;
        })}
        <polygon className="radar-area" points={outline((i) => (styles[i]!.minutes / max) * RADIUS)} />
        {rings.slice(1).map((ring) => (
          <text key={ring} className="axis ring" x={5} y={-(ring / max) * RADIUS} dy="-0.35em" aria-hidden="true">
            {ring.toLocaleString()}
          </text>
        ))}

        {styles.map(({ style, minutes }, i) => {
          const [x, y] = point(i, (minutes / max) * RADIUS);
          const [labelX, labelY] = point(i, RADIUS + 24);
          const isFocused = style === focus;
          const toggle = () => onFocus(isFocused ? null : style);
          return (
            <g
              key={style}
              className={`radar-style ${isFocused ? "is-focused" : ""}`}
              role="button"
              tabIndex={0}
              aria-pressed={isFocused}
              aria-label={`${style}, ${minutes} minutes`}
              onClick={toggle}
              onKeyDown={(event) => {
                if (event.key === "Enter" || event.key === " ") {
                  event.preventDefault();
                  toggle();
                }
              }}
              {...tip.bind(<><strong>{minutes.toLocaleString()} min</strong> {style}</>)}
            >
              <circle className="hit" cx={x} cy={y} r={14} />
              <circle className="radar-dot" cx={x} cy={y} r={isFocused ? 6 : 4} />
              <text
                x={labelX}
                y={labelY}
                dy="0.35em"
                textAnchor={Math.abs(labelX) < 1 ? "middle" : labelX > 0 ? "start" : "end"}
              >
                {style}
              </text>
            </g>
          );
        })}
      </svg>
      {tip.node}
    </div>
  );
}
