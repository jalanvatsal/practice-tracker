import { useCallback, useEffect, useState } from "react";

export const STYLES = ["Waving", "Popping", "Animation", "Boogaloo", "Tutting", "Mixed"] as const;
export const MODES = ["Technique", "Musicality", "Freestyle"] as const;

export type Style = (typeof STYLES)[number];
export type Mode = (typeof MODES)[number];

export interface Session {
  id: number;
  day: string;
  minutes: number;
  effort: number;
  load: number;
  note: string | null;
  blocks: { style: Style; mode: Mode; minutes: number }[];
}

export interface Day {
  day: string;
  minutes: number;
  by_style: Record<Style, number>;
}

export interface TodayData {
  day: string;
  streak: number;
  week_minutes: number;
  week_goal: number;
  week: Day[];
  quiet: { style: Style; days_since: number | null }[];
  last_session: Session | null;
  lifetime: { hours: number; sessions: number; average_minutes: number };
}

export interface StyleTotal {
  style: Style;
  minutes: number;
  by_mode: Record<Mode, number>;
}

export interface WeekLoad {
  week: string;
  total: number;
  by_style: Record<Style, number>;
}

export interface ReviewData {
  day: string;
  styles: StyleTotal[];
  load: WeekLoad[];
  recent_average_load: number | null;
  days: Day[];
  sessions: Session[];
}

/** Load an endpoint, and refresh it whenever you come back to the window. */
export function useApi<T>(path: string) {
  const [data, setData] = useState<T | null>(null);
  const [failed, setFailed] = useState(false);

  const load = useCallback(async () => {
    try {
      const response = await fetch(path);
      if (!response.ok) throw new Error(`${path} returned ${response.status}`);
      setData(await response.json());
      setFailed(false);
    } catch (error) {
      console.error(error);
      setFailed(true);
    }
  }, [path]);

  useEffect(() => {
    void load();
    window.addEventListener("focus", load);
    return () => window.removeEventListener("focus", load);
  }, [load]);

  return { data, failed, reload: load };
}

/** Format an API date, which is a calendar day with no time zone. */
export function formatDay(day: string, options: Intl.DateTimeFormatOptions) {
  return new Date(`${day}T12:00:00`).toLocaleDateString("en-US", options);
}
