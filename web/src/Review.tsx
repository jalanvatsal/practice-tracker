import { useState } from "react";

import { MODES, type ReviewData, STYLES, type Session, type Style, formatDay, useApi } from "./api";
import { Heatmap } from "./charts/Heatmap";
import { LoadChart } from "./charts/LoadChart";
import { Radar } from "./charts/Radar";
import { EmptyLab, Loading, Panel } from "./ui";

export type Focus = Style | null;

export function Review() {
  const { data, failed, reload } = useApi<ReviewData>("/api/review");
  const [focus, setFocus] = useState<Focus>(null);

  if (!data) return <Loading failed={failed} reload={reload} />;
  if (!data.sessions.length) return <EmptyLab />;

  const included = data.styles.filter((s) => !focus || s.style === focus);
  const sessions = data.sessions.filter(
    (s) => !focus || s.blocks.some((block) => block.style === focus),
  );

  return (
    <div className={`review ${focus ? "has-focus" : ""}`}>
      <fieldset className="lens reveal">
        <legend>Focus on</legend>
        {[null, ...STYLES].map((style) => (
          <label key={style ?? "all"}>
            <input type="radio" name="focus" checked={focus === style} onChange={() => setFocus(style)} />
            <span>{style ?? "Everything"}</span>
          </label>
        ))}
      </fieldset>

      <Panel id="load" title="Session load" hint="Effort × minutes, last 12 weeks" order={1} className="wide">
        <LoadChart weeks={data.load} average={data.recent_average_load} focus={focus} />
      </Panel>

      <Panel id="distribution" title="Practice distribution" hint="Minutes, all time" order={2} className="narrow">
        <Radar styles={data.styles} focus={focus} onFocus={setFocus} />
        <dl className="modes">
          {MODES.map((mode) => (
            <div key={mode}>
              <dt>{mode}</dt>
              <dd>
                {included.reduce((sum, s) => sum + s.by_mode[mode], 0).toLocaleString()} min
              </dd>
            </div>
          ))}
        </dl>
      </Panel>

      <Panel id="activity" title="Activity" hint="Minutes a day, last 16 weeks" order={3}>
        <Heatmap days={data.days} focus={focus} />
      </Panel>

      <Panel
        id="entries"
        title="Lab entries"
        hint={focus ? `${sessions.length} with ${focus}` : `${sessions.length} total`}
        order={4}
        className="wide"
      >
        <Entries key={focus ?? "all"} sessions={sessions} focus={focus} />
      </Panel>
    </div>
  );
}

const PAGE = 10;

function Entries({ sessions, focus }: { sessions: Session[]; focus: Focus }) {
  const [showAll, setShowAll] = useState(false);
  if (!sessions.length) return <p className="muted">No {focus} sessions yet.</p>;

  return (
    <>
      <div className="table-scroll">
        <table>
          <thead>
            <tr>
              <th scope="col">Date</th>
              <th scope="col">Practiced</th>
              <th scope="col" className="right">Minutes</th>
              <th scope="col" className="right">Effort</th>
              <th scope="col" className="right">Load</th>
              <th scope="col">Note</th>
            </tr>
          </thead>
          <tbody>
            {(showAll ? sessions : sessions.slice(0, PAGE)).map((session) => (
              <tr key={session.id}>
                <td className="nowrap">
                  {formatDay(session.day, { month: "short", day: "numeric", year: "numeric" })}
                </td>
                <td>
                  {session.blocks.map((block, i) => (
                    <span key={i} className={`practiced ${block.style === focus ? "in-focus" : ""}`}>
                      {block.style} <span className="muted">{block.mode} {block.minutes}m</span>
                    </span>
                  ))}
                </td>
                <td className="right">{session.minutes}</td>
                <td className="right">{session.effort}</td>
                <td className="right">{session.load.toLocaleString()}</td>
                <td className="muted">{session.note}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {sessions.length > PAGE && (
        <button type="button" className="button" onClick={() => setShowAll(!showAll)}>
          {showAll ? "Show recent" : `Show all ${sessions.length}`}
        </button>
      )}
    </>
  );
}
