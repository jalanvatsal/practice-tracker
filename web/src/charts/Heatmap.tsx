import { type Day, formatDay } from "../api";
import type { Focus } from "../Review";
import { useTip } from "../ui";

const LEVELS = [1, 30, 60, 90]; // minutes at which each shade starts
const WEEKDAYS = ["Mon", "", "Wed", "", "Fri", "", "Sun"];

const level = (minutes: number) => LEVELS.filter((start) => minutes >= start).length;

/** `days` starts on a Monday and ends today. */
export function Heatmap({ days, focus }: { days: Day[]; focus: Focus }) {
  const tip = useTip();
  const minutesOn = (day: Day) => (focus ? day.by_style[focus] : day.minutes);
  const active = days.filter((day) => minutesOn(day) > 0).length;
  const mondays = days.filter((_, i) => i % 7 === 0);

  return (
    <div className="heatmap">
      <div className="heat-body">
        <div className="heat-weekdays" aria-hidden="true">
          {WEEKDAYS.map((name, i) => <span key={i}>{name}</span>)}
        </div>
        <div className="heat-main">
          <div
            className="heat-grid"
            role="img"
            aria-label={`${focus ?? "Practice"} on ${active} of the last ${days.length} days`}
          >
            {days.map((day) => {
              const minutes = minutesOn(day);
              return (
                <span
                  key={day.day}
                  className={`heat-cell level-${level(minutes)}`}
                  {...tip.bind(
                    <>
                      <strong>{minutes} min</strong>{" "}
                      {formatDay(day.day, { weekday: "short", month: "short", day: "numeric" })}
                    </>,
                  )}
                />
              );
            })}
          </div>
          <div className="heat-months" aria-hidden="true">
            {mondays.map(({ day }, i) => {
              const month = formatDay(day, { month: "short" });
              const previous = mondays[i - 1];
              const isNew = !previous || formatDay(previous.day, { month: "short" }) !== month;
              // A label in the first column would collide with one right after it.
              const next = mondays[i + 1];
              const crowded = i === 0 && next && formatDay(next.day, { month: "short" }) !== month;
              return <span key={day}>{isNew && !crowded ? month : ""}</span>;
            })}
          </div>
        </div>
      </div>
      <p className="heat-key">
        <span>{active} active {active === 1 ? "day" : "days"}</span>
        <span className="heat-scale">
          0 {[0, 1, 2, 3, 4].map((n) => <i key={n} className={`heat-cell level-${n}`} />)} 90+ min
        </span>
      </p>
      {tip.node}
    </div>
  );
}
