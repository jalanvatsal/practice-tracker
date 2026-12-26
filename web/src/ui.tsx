import { type CSSProperties, type ReactNode, useState } from "react";

const revealed = new Set<string>();

interface PanelProps {
  id: string;
  title: string;
  hint?: ReactNode;
  order: number;
  className?: string;
  children: ReactNode;
}

/** A section that fades in, in order, the first time it is shown. */
export function Panel({ id, title, hint, order, className = "", children }: PanelProps) {
  const [isNew] = useState(() => !revealed.has(id));
  return (
    <section
      className={`panel ${isNew ? "reveal" : ""} ${className}`}
      style={{ "--order": order } as CSSProperties}
      aria-labelledby={id}
      onAnimationEnd={() => revealed.add(id)}
    >
      <header className="panel-head">
        <h2 id={id}>{title}</h2>
        {hint && <p>{hint}</p>}
      </header>
      {children}
    </section>
  );
}

interface Tip {
  content: ReactNode;
  x: number;
  y: number;
}

/** A tooltip shown above whichever mark is hovered or focused. */
export function useTip() {
  const [tip, setTip] = useState<Tip | null>(null);

  const bind = (content: ReactNode) => {
    const show = (event: { currentTarget: Element }) => {
      const box = event.currentTarget.getBoundingClientRect();
      const x = Math.min(Math.max(box.left + box.width / 2, 110), window.innerWidth - 110);
      setTip({ content, x, y: box.top });
    };
    const hide = () => setTip(null);
    return { onPointerEnter: show, onPointerLeave: hide, onFocus: show, onBlur: hide };
  };

  const node = tip && (
    <div className="tip" role="status" style={{ left: tip.x, top: tip.y }}>
      {tip.content}
    </div>
  );
  return { bind, node };
}

export function Loading({ failed, reload }: { failed: boolean; reload: () => void }) {
  if (!failed) return <p className="state" role="status">Loading the lab…</p>;
  return (
    <div className="state" role="alert">
      <p>Can't load your practice data. Check that <code>practice-tracker start</code> is still running.</p>
      <button type="button" className="button" onClick={reload}>Try again</button>
    </div>
  );
}

export function EmptyLab() {
  return (
    <div className="state">
      <p>No practice sessions have been logged yet. Log your first one from the terminal:</p>
      <code className="command">uv run practice-tracker log -b waving:technique:30 --effort 6</code>
    </div>
  );
}
