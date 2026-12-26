import { useEffect, useState } from "react";

import { useApi } from "./api";
import { CodeRain } from "./CodeRain";
import { Decode } from "./Decode";
import { Review } from "./Review";
import { Today } from "./Today";

const VIEWS = { today: "Today", review: "Review" } as const;
type View = keyof typeof VIEWS;

const viewFromUrl = (): View => (location.hash === "#review" ? "review" : "today");

function savedRain(): boolean {
  const saved = localStorage.getItem("rain");
  if (saved) return saved === "on";
  return !matchMedia("(prefers-reduced-motion: reduce)").matches;
}

export function App() {
  const [view, setView] = useState(viewFromUrl);
  const [raining, setRaining] = useState(savedRain);
  const { data: info } = useApi<{ demo: boolean }>("/api/info");

  useEffect(() => {
    const follow = () => {
      setView(viewFromUrl());
      window.scrollTo(0, 0);
    };
    window.addEventListener("hashchange", follow);
    return () => window.removeEventListener("hashchange", follow);
  }, []);

  const toggleRain = () => {
    localStorage.setItem("rain", raining ? "off" : "on");
    setRaining(!raining);
  };

  return (
    <>
      <CodeRain running={raining} />
      <div className="page">
        <header className="masthead">
          <h1><Decode text="Neo's Lab" /></h1>
          <nav aria-label="Views">
            {(Object.keys(VIEWS) as View[]).map((id) => (
              <a key={id} href={`#${id}`} aria-current={view === id ? "page" : undefined}>
                {VIEWS[id]}
              </a>
            ))}
          </nav>
          <div className="controls">
            {info?.demo && <span className="demo">Sample data</span>}
            <button type="button" className="button" onClick={toggleRain}>
              {raining ? "Pause rain" : "Play rain"}
            </button>
          </div>
        </header>
        <main>{view === "today" ? <Today /> : <Review />}</main>
      </div>
    </>
  );
}
