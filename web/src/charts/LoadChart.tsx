import { useLayoutEffect, useRef } from "react";

import { type WeekLoad, formatDay } from "../api";
import type { Focus } from "../Review";
import { useTip } from "../ui";
import { ticks } from "./scale";

const WIDTH = 1000;
const HEIGHT = 260;
const LEFT = 52;
const TOP = 24;
const BOTTOM = 30;
const PLOT = HEIGHT - TOP - BOTTOM;
const BAR = 30;

interface Props {
  weeks: WeekLoad[];
  average: number | null;
  focus: Focus;
}

/** A bar with a rounded top, resting on the line below it. */
function barPath(x: number, bottom: number, height: number) {
  const r = Math.min(4, height);
  const top = bottom - height;
  return `M${x} ${bottom}V${top + r}q0 ${-r} ${r} ${-r}h${BAR - 2 * r}q${r} 0 ${r} ${r}V${bottom}Z`;
}

export function LoadChart({ weeks, average, focus }: Props) {
  const tip = useTip();
  const scroller = useRef<HTMLDivElement>(null);

  // On narrow screens the chart scrolls sideways; start at this week.
  useLayoutEffect(() => {
    scroller.current!.scrollLeft = scroller.current!.scrollWidth;
  }, []);

  const scale = ticks(Math.max(average ?? 0, ...weeks.map((w) => w.total)));
  const max = scale.at(-1)!;
  const height = (value: number) => (value / max) * PLOT;
  const y = (value: number) => TOP + PLOT - height(value);
  const slot = (WIDTH - LEFT) / weeks.length;
  const last = weeks.length - 1;

  return (
    <div className="load">
      <div className="chart-scroll" ref={scroller}>
        <svg viewBox={`0 0 ${WIDTH} ${HEIGHT}`} role="group" aria-label="Session load per week">
          {scale.map((value) => (
            <g key={value} aria-hidden="true">
              <line className="grid" x1={LEFT} x2={WIDTH} y1={y(value)} y2={y(value)} />
              <text className="axis" x={LEFT - 12} y={y(value)} dy="0.35em" textAnchor="end">
                {value.toLocaleString()}
              </text>
            </g>
          ))}

          {weeks.map((week, i) => {
            const x = LEFT + slot * i + (slot - BAR) / 2;
            const focused = focus ? week.by_style[focus] : 0;
            const rest = week.total - focused;
            const gap = focused && rest ? 2 : 0;
            const name = i === last ? "This week so far" : `Week of ${formatDay(week.week, { month: "short", day: "numeric" })}`;
            const detail = focus ? `, ${focused.toLocaleString()} from ${focus}` : "";
            return (
              <g key={week.week}>
                {rest > 0 && (
                  <path
                    className={focus ? "bar-rest" : i === last ? "bar is-now" : "bar"}
                    d={barPath(x, y(focused) - gap, Math.max(height(rest) - gap, 1))}
                  />
                )}
                {focused > 0 && (
                  rest > 0
                    ? <rect className="bar-focus" x={x} y={y(focused)} width={BAR} height={height(focused)} />
                    : <path className="bar-focus" d={barPath(x, y(0), height(focused))} />
                )}
                <text className="axis" x={x + BAR / 2} y={HEIGHT - 8} textAnchor="middle" aria-hidden="true">
                  {i === last ? "This week" : formatDay(week.week, { month: "short", day: "numeric" })}
                </text>
                <rect
                  className="hit"
                  x={LEFT + slot * i}
                  y={TOP}
                  width={slot}
                  height={PLOT}
                  tabIndex={0}
                  role="img"
                  aria-label={`${name}: load ${week.total.toLocaleString()}${detail}`}
                  {...tip.bind(
                    <>
                      <strong>{week.total.toLocaleString()} load</strong> {name}
                      {focus && <span className="tip-focus">{focused.toLocaleString()} from {focus}</span>}
                    </>,
                  )}
                />
              </g>
            );
          })}

          {average !== null && (
            <line className="average" x1={LEFT} x2={WIDTH} y1={y(average)} y2={y(average)} aria-hidden="true" />
          )}
        </svg>
      </div>
      <ul className="legend">
        {focus && <li><i className="key-focus" />{focus}</li>}
        {focus && <li><i className="key-rest" />Everything else</li>}
        <li>
          {average === null
            ? "Your recent average appears after one full week."
            : <><i className="key-average" />Your recent average: {Math.round(average).toLocaleString()}</>}
        </li>
      </ul>
      {tip.node}
    </div>
  );
}
