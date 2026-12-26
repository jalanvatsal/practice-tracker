import type { CSSProperties } from "react";

import { type TodayData, formatDay, useApi } from "./api";
import { EmptyLab, Loading, Panel, useTip } from "./ui";

function streakLine(streak: number) {
  if (streak === 0) return "The lab is quiet.";
  if (streak === 1) return "One day in.";
  return `${streak} days running.`;
}

function quietLabel(days: number | null) {
  if (days === null) return "not yet";
  if (days === 0) return "today";
  return days === 1 ? "1 day" : `${days} days`;
}

export function Today() {
  const { data, failed, reload } = useApi<TodayData>("/api/today");
  if (!data) return <Loading failed={failed} reload={reload} />;
  if (!data.last_session) return <EmptyLab />;

  const { week_minutes: minutes, week_goal: goal, last_session: last, lifetime } = data;

  return (
    <div className="today">
      <div className="hero reveal">
        <div>
          <p className="hero-date">{formatDay(data.day, { weekday: "long", month: "long", day: "numeric" })}</p>
          <p className="hero-line">{streakLine(data.streak)}</p>
          <p className="hero-sub">
            {minutes >= goal
              ? `Weekly Neo Upgrades achieved: ${minutes} of ${goal} minutes.`
              : `Weekly Neo Upgrades needed: ${minutes} of ${goal} minutes. Back to training!`}
          </p>
        </div>
        <p className="hero-note">
          “I almost gave up. But I kept going even though it wasn't to my liking.{" "}
          <strong>Keep it going bro.”</strong>
        </p>
      </div>

      <Panel id="week" title="This week" hint={`${minutes} / ${goal} min`} order={1} className="week-panel">
        <Week data={data} />
      </Panel>

      <Panel id="quiet" title="What's gone quiet" hint="Time since each style" order={2}>
        <ul className="quiet">
          {data.quiet.map(({ style, days_since }) => (
            <li key={style}>
              <span>{style}</span>
              <span className={days_since === null ? "muted" : undefined}>{quietLabel(days_since)}</span>
            </li>
          ))}
        </ul>
      </Panel>

      <Panel
        id="last"
        title="Last session"
        hint={formatDay(last.day, { weekday: "short", month: "short", day: "numeric" })}
        order={3}
      >
        <ul className="blocks">
          {last.blocks.map((block, i) => (
            <li key={i}>
              <span>{block.style} <span className="muted">{block.mode}</span></span>
              <span>{block.minutes} min</span>
            </li>
          ))}
        </ul>
        <p className="equation">
          effort {last.effort} × {last.minutes} min = <strong>{last.load.toLocaleString()} load</strong>
        </p>
        {last.note && <p className="note">“{last.note}”</p>}
      </Panel>

      <Panel id="lifetime" title="All time" order={4}>
        <dl className="lifetime">
          <div><dt>Lab hours</dt><dd>{lifetime.hours}</dd></div>
          <div><dt>Sessions</dt><dd>{lifetime.sessions}</dd></div>
          <div><dt>Average minutes</dt><dd>{lifetime.average_minutes}</dd></div>
        </dl>
      </Panel>
    </div>
  );
}

function Week({ data }: { data: TodayData }) {
  const tip = useTip();
  const longest = Math.max(60, ...data.week.map((d) => d.minutes));
  const progress = Math.min(1, data.week_minutes / data.week_goal);

  return (
    <>
      <ol className="week">
        {data.week.map(({ day, minutes }) => {
          const name = formatDay(day, { weekday: "long" });
          const isFuture = day > data.day;
          return (
            <li
              key={day}
              className={day === data.day ? "is-now" : ""}
              tabIndex={isFuture ? undefined : 0}
              aria-label={isFuture ? `${name}, still to come` : `${name}, ${minutes} minutes`}
              {...(isFuture ? {} : tip.bind(<><strong>{minutes} min</strong> {name}</>))}
            >
              <span className="week-bar">
                <span style={{ height: `${(minutes / longest) * 100}%` }} />
              </span>
              <span className="week-day" aria-hidden="true">{formatDay(day, { weekday: "short" })}</span>
            </li>
          );
        })}
      </ol>
      <div
        className="goal"
        role="progressbar"
        aria-label="Weekly minutes"
        aria-valuemin={0}
        aria-valuemax={data.week_goal}
        aria-valuenow={Math.min(data.week_minutes, data.week_goal)}
        aria-valuetext={`${data.week_minutes} of ${data.week_goal} minutes`}
      >
        <span style={{ "--progress": progress } as CSSProperties} />
      </div>
      {tip.node}
    </>
  );
}
